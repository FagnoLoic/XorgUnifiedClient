"""Tests pour AudioSenderSubClient."""

import pytest
from xorg_audio_sender_sub_client.sender import AudioSenderSubClient, ModeCapture


class TestAudioSender:
    def test_creation(self):
        sender = AudioSenderSubClient(
            client_id="audio-sender-1",
            profil_id="profil-1",
            lieu_id="lieu-1",
            mode=ModeCapture.PUSH_TO_TALK,
        )
        assert sender.mode == ModeCapture.PUSH_TO_TALK
        assert sender.actif is False

    def test_capture_sans_demarrage(self):
        sender = AudioSenderSubClient(
            client_id="audio-sender-1",
            profil_id="profil-1",
            lieu_id="lieu-1",
        )
        with pytest.raises(RuntimeError):
            sender.demarrer_capture()
