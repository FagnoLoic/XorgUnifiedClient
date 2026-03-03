"""Capture audio depuis le microphone."""

import logging
import numpy as np

logger = logging.getLogger(__name__)


class AudioCapture:
    """Capture audio via sounddevice — PCM float32 mono 16kHz."""

    def __init__(self, samplerate: int = 16000, channels: int = 1) -> None:
        self._samplerate = samplerate
        self._channels = channels
        self._stream = None
        self._buffer: list[np.ndarray] = []

    @property
    def samplerate(self) -> int:
        return self._samplerate

    def demarrer(self) -> None:
        """Demarre la capture audio."""
        import sounddevice as sd
        self._buffer = []
        self._stream = sd.InputStream(
            samplerate=self._samplerate,
            channels=self._channels,
            dtype="float32",
            callback=self._callback,
        )
        self._stream.start()
        logger.info("Capture audio demarree (%d Hz, %d ch)", self._samplerate, self._channels)

    def arreter(self) -> bytes:
        """Arrete la capture et retourne les bytes audio PCM."""
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        if not self._buffer:
            return b""

        audio = np.concatenate(self._buffer)
        self._buffer = []
        return audio.tobytes()

    def _callback(self, indata, frames, time, status):
        if status:
            logger.warning("Audio status: %s", status)
        self._buffer.append(indata.copy())
