"""Tests pour BaseSenderSubClient."""

import pytest
from unittest.mock import AsyncMock, patch

from xorg_client_sdk.base_sender import BaseSenderSubClient


class MockSender(BaseSenderSubClient):
    """Sender concret pour les tests."""
    pass


class TestBaseSender:
    def test_creation(self):
        sender = MockSender(
            client_id="test-sender",
            profil_id="profil-1",
            lieu_id="lieu-1",
        )
        assert sender._client_id == "test-sender"
        assert sender.actif is False

    async def test_demarrer_arreter(self):
        sender = MockSender(
            client_id="test-sender",
            profil_id="profil-1",
            lieu_id="lieu-1",
        )
        await sender.demarrer()
        assert sender.actif is True
        assert sender._client_bus is not None

        await sender.arreter()
        assert sender.actif is False
        assert sender._client_bus is None

    async def test_envoyer_sans_demarrage(self):
        sender = MockSender(
            client_id="test-sender",
            profil_id="profil-1",
            lieu_id="lieu-1",
        )
        with pytest.raises(RuntimeError, match="non demarre"):
            await sender.envoyer("test")
