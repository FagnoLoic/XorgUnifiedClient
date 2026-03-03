"""Client d'authentification vers XorgAuthService."""

import logging

import httpx

logger = logging.getLogger(__name__)


class AuthError(Exception):
    """Erreur d'authentification."""


class AuthClient:
    """Client pour l'authentification via XorgAuthService."""

    def __init__(self, url_base: str = "http://localhost:8006") -> None:
        self._url_base = url_base.rstrip("/")

    async def login(self, nom: str, mot_de_passe: str) -> dict:
        """POST /auth/login -> {token, id, nom_utilisateur}."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self._url_base}/auth/login",
                    json={"nom": nom, "mot_de_passe": mot_de_passe},
                )
                if response.status_code == 401:
                    raise AuthError("Identifiants invalides")
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as exc:
                raise AuthError(f"Service d'authentification injoignable: {exc}") from exc

    async def me(self, token: str) -> dict:
        """GET /auth/me -> {id, nom}."""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self._url_base}/auth/me",
                    headers={"Authorization": f"Bearer {token}"},
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPError as exc:
                raise AuthError(f"Service d'authentification injoignable: {exc}") from exc
