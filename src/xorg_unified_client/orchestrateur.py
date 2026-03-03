"""Orchestrateur de sub-clients — gere le cycle de vie."""

import asyncio
import logging
from dataclasses import dataclass, field

import httpx

from xorg_client_sdk import ClientRegistry, EmetteurHeartbeat
from xorg_core_models.enums import ModaliteType, TypeService

from xorg_unified_client.config import ConfigUnifiedClient

logger = logging.getLogger(__name__)


@dataclass
class SubClientActif:
    nom: str
    instance: object
    type: str  # "sender" ou "interpretor"


class Orchestrateur:
    """Gere le cycle de vie des sub-clients."""

    def __init__(self, config: ConfigUnifiedClient, user_id: str, profil_id: str = "profil-1", lieu_id: str = "lieu-1") -> None:
        self._config = config
        self._user_id = user_id
        self._profil_id = profil_id
        self._lieu_id = lieu_id
        self._sub_clients: list[SubClientActif] = []
        self._http_client: httpx.AsyncClient | None = None
        self._client_registry: ClientRegistry | None = None
        self._emetteur: EmetteurHeartbeat | None = None
        self._port_courant = config.callback.port_base

    @property
    def sub_clients(self) -> list[SubClientActif]:
        return list(self._sub_clients)

    def _prochain_port(self) -> int:
        port = self._port_courant
        self._port_courant += 1
        return port

    async def demarrer(
        self,
        clavier_sender: bool = False,
        audio_sender: bool = False,
        clavier_interpretor: bool = False,
        audio_interpretor: bool = False,
    ) -> None:
        """Demarre les sub-clients coches."""
        self._http_client = httpx.AsyncClient()
        self._client_registry = ClientRegistry(self._http_client, self._config.registry.url)

        # Enregistrer le client unifie au Registry
        try:
            endpoint_base = f"http://localhost:{self._config.callback.port_base}"
            await self._client_registry.enregistrer(
                id=self._config.client.id,
                nom="XorgUnifiedClient",
                type_service=TypeService.CLIENT,
                endpoint=endpoint_base,
                version="0.1.0",
                description="Client desktop unifie",
            )
            logger.info("UnifiedClient enregistre au Registry")
        except Exception as exc:
            logger.warning("Registry indisponible: %s", exc)

        # Heartbeat
        self._emetteur = EmetteurHeartbeat(self._client_registry, self._config.client.id)
        await self._emetteur.demarrer()

        kwargs_sender = {
            "client_id": self._config.client.id,
            "profil_id": self._profil_id,
            "lieu_id": self._lieu_id,
            "user_id": self._user_id,
            "bus_input_url": self._config.bus_input.url,
            "registry_url": self._config.registry.url,
        }

        if clavier_sender:
            from xorg_keyboard_sender_sub_client import KeyboardSenderSubClient
            sender = KeyboardSenderSubClient(**kwargs_sender)
            await sender.demarrer()
            self._sub_clients.append(SubClientActif("Clavier Sender", sender, "sender"))

        if audio_sender:
            from xorg_audio_sender_sub_client import AudioSenderSubClient
            from xorg_audio_sender_sub_client.sender import ModeCapture
            mode = ModeCapture(self._config.audio.mode)
            sender = AudioSenderSubClient(mode=mode, **kwargs_sender)
            await sender.demarrer()
            self._sub_clients.append(SubClientActif("Audio Sender", sender, "sender"))

        if clavier_interpretor:
            from xorg_keyboard_interpretor_sub_client import KeyboardInterpretorSubClient
            port = self._prochain_port()
            interp = KeyboardInterpretorSubClient(
                client_id=f"{self._config.client.id}-kb-interp",
                callback_port=port,
            )
            await interp.demarrer()
            self._sub_clients.append(SubClientActif("Clavier Interpretor", interp, "interpretor"))

        if audio_interpretor:
            from xorg_audio_interpretor_sub_client import AudioInterpretorSubClient
            port = self._prochain_port()
            interp = AudioInterpretorSubClient(
                client_id=f"{self._config.client.id}-audio-interp",
                callback_port=port,
                cache_dir=self._config.audio.cache_dir,
            )
            await interp.demarrer()
            self._sub_clients.append(SubClientActif("Audio Interpretor", interp, "interpretor"))

        logger.info("Orchestrateur demarre avec %d sub-clients", len(self._sub_clients))

    async def arreter(self) -> None:
        """Arrete tous les sub-clients."""
        for sc in self._sub_clients:
            try:
                await sc.instance.arreter()
                logger.info("Sub-client %s arrete", sc.nom)
            except Exception as exc:
                logger.warning("Erreur arret %s: %s", sc.nom, exc)
        self._sub_clients.clear()

        if self._emetteur:
            await self._emetteur.arreter()

        if self._client_registry:
            try:
                await self._client_registry.desinscrire(self._config.client.id)
            except Exception:
                pass

        if self._http_client:
            await self._http_client.aclose()

        logger.info("Orchestrateur arrete")

    def trouver_sender(self, nom: str):
        """Trouve un sender par nom."""
        for sc in self._sub_clients:
            if sc.type == "sender" and nom.lower() in sc.nom.lower():
                return sc.instance
        return None
