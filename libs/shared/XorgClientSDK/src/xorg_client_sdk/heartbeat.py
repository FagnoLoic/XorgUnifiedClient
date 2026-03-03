"""Emetteur de heartbeat periodique vers le ServiceRegistry."""

import asyncio
import logging

from xorg_client_sdk.client_registry import ClientRegistry, RegistryIndisponibleError

logger = logging.getLogger(__name__)


class EmetteurHeartbeat:
    def __init__(
        self,
        client_registry: ClientRegistry,
        service_id: str,
        intervalle: int = 10,
    ) -> None:
        self._client_registry = client_registry
        self._service_id = service_id
        self._intervalle = intervalle
        self._tache: asyncio.Task | None = None

    async def _boucle(self) -> None:
        while True:
            try:
                await self._client_registry.heartbeat(self._service_id)
                logger.debug("Heartbeat envoye pour %s", self._service_id)
            except RegistryIndisponibleError:
                logger.warning("Heartbeat echoue pour %s", self._service_id)
            await asyncio.sleep(self._intervalle)

    async def demarrer(self) -> None:
        if self._tache is None:
            self._tache = asyncio.create_task(self._boucle())
            logger.info("EmetteurHeartbeat demarre pour %s", self._service_id)

    async def arreter(self) -> None:
        if self._tache is not None:
            self._tache.cancel()
            try:
                await self._tache
            except asyncio.CancelledError:
                pass
            self._tache = None
            logger.info("EmetteurHeartbeat arrete pour %s", self._service_id)
