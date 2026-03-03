"""AudioInterpretorSubClient — joue de l'audio WAV."""

import base64
import logging

from xorg_client_sdk import BaseInterpretorSubClient
from xorg_audio_interpretor_sub_client.cache import CacheFichierAudio
from xorg_audio_interpretor_sub_client.lecteur import LecteurAudio

logger = logging.getLogger(__name__)


class AudioInterpretorSubClient(BaseInterpretorSubClient):
    """Sub-client interpreteur audio — lecture WAV + cache local."""

    def __init__(self, cache_dir: str = "cache/audio", **kwargs) -> None:
        super().__init__(**kwargs)
        self._cache = CacheFichierAudio(cache_dir)
        self._lecteur = LecteurAudio()

    def traiter_commande(self, body: dict) -> dict:
        """Traite une commande audio recue via callback.

        Protocol:
        - payload_brut present → decode base64, joue (TTS ou re-livraison)
        - contenu + classification=FSM → cherche dans cache, sinon missing_file
        - Sinon → ok
        """
        payload_brut = body.get("payload_brut")
        contenu = body.get("contenu", "")
        classification = body.get("classification", "")

        # Cas 1: payload_brut (WAV base64) — jouer directement
        if payload_brut:
            try:
                wav_bytes = base64.b64decode(payload_brut)
                self._lecteur.jouer_bytes(wav_bytes)

                # Si c'est un fichier FSM re-livre, le cacher
                if contenu and classification == "FSM":
                    self._cache.sauvegarder(contenu, wav_bytes)

                return {"status": "ok"}
            except Exception as exc:
                logger.error("Erreur lecture audio payload_brut: %s", exc)
                return {"status": "error", "detail": str(exc)}

        # Cas 2: FSM sans payload_brut — chercher dans le cache
        if classification == "FSM" and contenu:
            cached = self._cache.lire(contenu)
            if cached is not None:
                try:
                    self._lecteur.jouer_bytes(cached)
                    return {"status": "ok"}
                except Exception as exc:
                    logger.error("Erreur lecture cache: %s", exc)
                    return {"status": "error", "detail": str(exc)}
            else:
                logger.info("Fichier audio manquant dans le cache: %s", contenu)
                return {"status": "missing_file", "fichier": contenu}

        # Cas 3: Pas d'audio a jouer
        return {"status": "ok"}
