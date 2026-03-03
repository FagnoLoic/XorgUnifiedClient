"""Voice Activity Detection — detection de parole."""

import logging
import numpy as np

logger = logging.getLogger(__name__)


class VoiceActivityDetector:
    """Detecteur d'activite vocale basique (energy-based)."""

    def __init__(self, seuil_energie: float = 0.01, duree_silence_ms: int = 1000) -> None:
        self._seuil_energie = seuil_energie
        self._duree_silence_ms = duree_silence_ms

    def est_parole(self, audio_chunk: np.ndarray) -> bool:
        """Detecte si un chunk audio contient de la parole."""
        energie = np.mean(np.abs(audio_chunk))
        return float(energie) > self._seuil_energie
