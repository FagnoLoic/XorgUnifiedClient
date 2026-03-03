"""Client HTTP vers le EventBusInputAPI."""

import base64
from uuid import uuid4

import httpx


class BusInputIndisponibleError(Exception):
    """Le EventBusInputAPI est injoignable."""


class ClientBusInput:
    """Client pour envoyer des commandes au EventBusInputAPI (fire-and-forget)."""

    def __init__(
        self,
        client: httpx.AsyncClient,
        url_base: str,
        client_id: str,
        profil_id: str,
        lieu_id: str,
        user_id: str | None = None,
    ) -> None:
        self._client = client
        self._url_base = url_base.rstrip("/")
        self._client_id = client_id
        self._user_id = user_id
        self._profil_id = profil_id
        self._lieu_id = lieu_id
        self._session_id = str(uuid4())

    @property
    def session_id(self) -> str:
        return self._session_id

    async def envoyer(
        self,
        contenu: str,
        modalite: str = "KEYBOARD",
        payload_brut: bytes | None = None,
    ) -> dict:
        """Envoie une commande au EventBusInputAPI."""
        payload = {
            "id": str(uuid4()),
            "user_id": self._user_id,
            "source_id": self._client_id,
            "source_type": "CLIENT",
            "modalite": modalite,
            "contenu": contenu,
            "session_id": self._session_id,
            "contexte": {
                "profil_id": self._profil_id,
                "lieu_id": self._lieu_id,
            },
            "priorite": "NORMALE",
            "trace": [],
        }
        if payload_brut is not None:
            payload["payload_brut"] = base64.b64encode(payload_brut).decode("ascii")

        try:
            response = await self._client.post(
                f"{self._url_base}/commandes",
                json=payload,
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            raise BusInputIndisponibleError(
                f"Erreur lors de l'envoi au EventBusInputAPI: {exc}"
            ) from exc

    async def health(self) -> dict:
        try:
            response = await self._client.get(f"{self._url_base}/health")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            raise BusInputIndisponibleError(
                f"EventBusInputAPI injoignable: {exc}"
            ) from exc
