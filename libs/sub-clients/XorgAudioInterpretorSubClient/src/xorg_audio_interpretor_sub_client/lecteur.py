"""Lecteur audio — playback WAV via sounddevice."""

import io
import logging

import numpy as np
import soundfile as sf

logger = logging.getLogger(__name__)


class LecteurAudio:
    """Joue des fichiers ou bytes WAV via sounddevice."""

    def jouer_fichier(self, chemin: str) -> None:
        """Joue un fichier WAV."""
        import sounddevice as sd
        data, samplerate = sf.read(chemin, dtype="float32")
        sd.play(data, samplerate)
        sd.wait()
        logger.info("Audio joue: %s", chemin)

    def jouer_bytes(self, wav_bytes: bytes) -> None:
        """Joue des bytes WAV."""
        import sounddevice as sd
        with io.BytesIO(wav_bytes) as buf:
            data, samplerate = sf.read(buf, dtype="float32")
        sd.play(data, samplerate)
        sd.wait()
        logger.info("Audio joue: %d bytes", len(wav_bytes))
