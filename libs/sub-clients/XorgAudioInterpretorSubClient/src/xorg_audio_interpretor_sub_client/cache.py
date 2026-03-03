"""Cache local de fichiers audio WAV."""

import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class CacheFichierAudio:
    """Cache local pour les fichiers audio WAV."""

    def __init__(self, repertoire: str = "cache/audio") -> None:
        self._repertoire = Path(repertoire)
        self._repertoire.mkdir(parents=True, exist_ok=True)

    def chemin(self, nom_fichier: str) -> Path:
        return self._repertoire / nom_fichier

    def existe(self, nom_fichier: str) -> bool:
        return self.chemin(nom_fichier).exists()

    def lire(self, nom_fichier: str) -> bytes | None:
        chemin = self.chemin(nom_fichier)
        if chemin.exists():
            return chemin.read_bytes()
        return None

    def sauvegarder(self, nom_fichier: str, data: bytes) -> None:
        chemin = self.chemin(nom_fichier)
        chemin.write_bytes(data)
        logger.info("Fichier cache: %s (%d bytes)", nom_fichier, len(data))
