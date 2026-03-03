"""Classe de base abstraite pour les sub-clients interpreteurs (Interpretor)."""

import logging
from abc import ABC, abstractmethod

from xorg_client_sdk.serveur_callback import ServeurCallback

logger = logging.getLogger(__name__)


class BaseInterpretorSubClient(ABC):
    """Base abstraite pour un sub-client interpreteur."""

    def __init__(
        self,
        client_id: str,
        callback_port: int = 9000,
    ) -> None:
        self._client_id = client_id
        self._callback_port = callback_port
        self._serveur: ServeurCallback | None = None
        self._actif = False

    @property
    def actif(self) -> bool:
        return self._actif

    @property
    def callback_port(self) -> int:
        return self._callback_port

    @property
    def callback_endpoint(self) -> str:
        return f"http://localhost:{self._callback_port}/callback"

    async def demarrer(self) -> None:
        """Demarre le serveur callback."""
        self._serveur = ServeurCallback(
            port=self._callback_port,
            on_reponse=self._on_callback,
        )
        await self._serveur.demarrer()
        self._actif = True
        logger.info("Interpretor %s demarre sur port %d", self._client_id, self._callback_port)

    async def arreter(self) -> None:
        """Arrete le serveur callback."""
        self._actif = False
        if self._serveur is not None:
            await self._serveur.arreter()
            self._serveur = None
        logger.info("Interpretor %s arrete", self._client_id)

    def _on_callback(self, body: dict) -> dict:
        """Handler interne pour les callbacks. Delegue a traiter_commande."""
        try:
            return self.traiter_commande(body)
        except Exception as exc:
            logger.error("Erreur dans traiter_commande: %s", exc)
            return {"status": "error", "detail": str(exc)}

    @abstractmethod
    def traiter_commande(self, body: dict) -> dict:
        """Traite une commande recue via callback.

        Doit retourner un dict avec au minimum {"status": "ok"}.
        Pour le protocol missing_file, retourner {"status": "missing_file", "fichier": "nom.wav"}.
        """
        ...
