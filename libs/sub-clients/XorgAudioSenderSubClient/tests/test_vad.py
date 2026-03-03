"""Tests pour VoiceActivityDetector."""

import numpy as np
from xorg_audio_sender_sub_client.vad import VoiceActivityDetector


class TestVAD:
    def test_silence(self):
        vad = VoiceActivityDetector(seuil_energie=0.01)
        silence = np.zeros(1600, dtype=np.float32)
        assert vad.est_parole(silence) is False

    def test_parole(self):
        vad = VoiceActivityDetector(seuil_energie=0.01)
        bruit = np.random.randn(1600).astype(np.float32) * 0.5
        assert vad.est_parole(bruit) is True
