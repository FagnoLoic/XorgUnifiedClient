"""Tests pour KeyboardSenderSubClient."""

import pytest
from xorg_keyboard_sender_sub_client.sender import KeyboardSenderSubClient


class TestKeyboardSender:
    def test_creation(self):
        sender = KeyboardSenderSubClient(
            client_id="kb-sender-1",
            profil_id="profil-1",
            lieu_id="lieu-1",
        )
        assert sender._client_id == "kb-sender-1"
        assert sender.actif is False

    async def test_envoyer_sans_demarrage(self):
        sender = KeyboardSenderSubClient(
            client_id="kb-sender-1",
            profil_id="profil-1",
            lieu_id="lieu-1",
        )
        with pytest.raises(RuntimeError):
            await sender.envoyer_texte("hello")
