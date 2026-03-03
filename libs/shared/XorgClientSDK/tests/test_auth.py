"""Tests pour AuthClient."""

import pytest
import httpx
import respx

from xorg_client_sdk.auth import AuthClient, AuthError


class TestAuthClient:
    @respx.mock
    async def test_login_succes(self):
        respx.post("http://localhost:8006/auth/login").respond(
            200, json={"token": "abc", "id": "1", "nom_utilisateur": "alice"}
        )
        client = AuthClient()
        result = await client.login("alice", "secret")
        assert result["token"] == "abc"
        assert result["nom_utilisateur"] == "alice"

    @respx.mock
    async def test_login_invalide(self):
        respx.post("http://localhost:8006/auth/login").respond(401)
        client = AuthClient()
        with pytest.raises(AuthError, match="Identifiants invalides"):
            await client.login("alice", "bad")

    @respx.mock
    async def test_me_succes(self):
        respx.get("http://localhost:8006/auth/me").respond(
            200, json={"id": "1", "nom": "alice"}
        )
        client = AuthClient()
        result = await client.me("token-abc")
        assert result["nom"] == "alice"
