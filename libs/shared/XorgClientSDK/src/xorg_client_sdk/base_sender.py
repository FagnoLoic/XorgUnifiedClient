"""Classe de base abstraite pour les sub-clients emetteurs (Sender)."""

import logging
from abc import ABC, abstractmethod

import httpx

from xorg_client_sdk.client_bus_input import ClientBusInput
from xorg_client_sdk.client_registry import ClientRegistry
from xorg_client_sdk.heartbeat import EmetteurHeartbeat

logger = logging.getLogger(__name__)


class BaseSenderSubClient(ABC):
    """Base abstraite pour un sub-client emetteur."""

    def __init__(
        self,
        client_id: str,
        profil_id: str,
        lieu_id: str,
        user_id: str | None = None,
        bus_input_url: str = "http://localhost:8002",
        registry_url: str = "http://localhost:8001",
    ) -> None:
        self._client_id = client_id
        self._profil_id = profil_id
        self._lieu_id = lieu_id
        self._user_id = user_id
        self._bus_input_url = bus_input_url
        self._registry_url = registry_url
        self._http_client: httpx.AsyncClient | None = None
        self._client_bus: ClientBusInput | None = None
        self._actif = False

    @property
    def actif(self) -> bool:
        return self._actif

    async def demarrer(self) -> None:
        """Demarre le sub-client sender."""
        self._http_client = httpx.AsyncClient()
        self._client_bus = ClientBusInput(
            client=self._http_client,
            url_base=self._bus_input_url,
            client_id=self._client_id,
            profil_id=self._profil_id,
            lieu_id=self._lieu_id,
            user_id=self._user_id,
        )
        self._actif = True
        logger.info("Sender %s demarre", self._client_id)

    async def arreter(self) -> None:
        """Arrete le sub-client sender."""
        self._actif = False
        if self._http_client is not None:
            await self._http_client.aclose()
            self._http_client = None
        self._client_bus = None
        logger.info("Sender %s arrete", self._client_id)

    async def envoyer(
        self,
        contenu: str,
        modalite: str = "KEYBOARD",
        payload_brut: bytes | None = None,
    ) -> dict:
        """Envoie une commande via le BusInput."""
        if self._client_bus is None:
            raise RuntimeError("Sender non demarre")
        return await self._client_bus.envoyer(contenu, modalite, payload_brut)
