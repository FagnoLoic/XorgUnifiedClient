"""Serveur HTTP local pour recevoir les reponses asynchrones via EventBusOutput."""

import asyncio
import logging
from collections.abc import Callable, Awaitable

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class ServeurCallback:
    def __init__(
        self,
        port: int = 9000,
        on_reponse: Callable[[dict], dict | Awaitable[dict]] | None = None,
    ) -> None:
        self._port = port
        self._on_reponse = on_reponse
        self._app = FastAPI(title="XorgSubClient Callback")
        self._server: asyncio.Task | None = None
        self._setup_routes()

    def _setup_routes(self) -> None:
        @self._app.get("/health")
        async def health():
            return {"statut": "ok", "service": "XorgSubClient-Callback"}

        @self._app.post("/callback")
        async def callback(request: Request):
            body = await request.json()
            logger.debug("Callback recu: %s", body.get("id", "?"))
            response_data = {"status": "ok"}
            if self._on_reponse is not None:
                try:
                    result = self._on_reponse(body)
                    if asyncio.iscoroutine(result) or asyncio.isfuture(result):
                        result = await result
                    if isinstance(result, dict):
                        response_data = result
                except Exception as exc:
                    logger.warning("Erreur dans le handler on_reponse: %s", exc)
            return JSONResponse(status_code=200, content=response_data)

    @property
    def app(self) -> FastAPI:
        return self._app

    async def demarrer(self) -> None:
        import uvicorn
        config = uvicorn.Config(
            self._app, host="0.0.0.0", port=self._port, log_level="warning",
        )
        server = uvicorn.Server(config)
        self._server = asyncio.create_task(server.serve())
        logger.info("ServeurCallback demarre sur le port %d", self._port)

    async def arreter(self) -> None:
        if self._server is not None:
            self._server.cancel()
            try:
                await self._server
            except asyncio.CancelledError:
                pass
            self._server = None
            logger.info("ServeurCallback arrete")
