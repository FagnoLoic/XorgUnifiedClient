"""Client HTTP vers le ServiceRegistry."""

import logging

import httpx

from xorg_core_models.enums import ModaliteType, TypeService

logger = logging.getLogger(__name__)


class RegistryIndisponibleError(Exception):
    """Le ServiceRegistry est injoignable."""


class ClientRegistry:
    def __init__(self, client: httpx.AsyncClient, url_base: str) -> None:
        self._client = client
        self._url_base = url_base.rstrip("/")

    async def enregistrer(
        self,
        id: str,
        nom: str,
        type_service: TypeService,
        endpoint: str,
        version: str = "0.1.0",
        description: str = "",
        modalite: ModaliteType | None = None,
        capacites: dict | None = None,
    ) -> dict:
        payload = {
            "id": id,
            "nom": nom,
            "type_service": type_service.value,
            "endpoint": endpoint,
            "version": version,
            "description": description,
        }
        if modalite is not None:
            payload["modalite"] = modalite.value
        if capacites is not None:
            payload["capacites"] = capacites
        try:
            response = await self._client.post(
                f"{self._url_base}/services", json=payload
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            raise RegistryIndisponibleError(f"Registry injoignable: {exc}") from exc

    async def desinscrire(self, service_id: str) -> None:
        try:
            response = await self._client.delete(
                f"{self._url_base}/services/{service_id}"
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RegistryIndisponibleError(f"Registry injoignable: {exc}") from exc

    async def decouvrir(
        self, type_service: TypeService | None = None
    ) -> list:
        params = {}
        if type_service is not None:
            params["type_service"] = type_service.value
        try:
            response = await self._client.get(
                f"{self._url_base}/services", params=params
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            raise RegistryIndisponibleError(f"Registry injoignable: {exc}") from exc

    async def heartbeat(self, service_id: str) -> None:
        try:
            response = await self._client.put(
                f"{self._url_base}/services/{service_id}/heartbeat"
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RegistryIndisponibleError(f"Registry injoignable: {exc}") from exc
