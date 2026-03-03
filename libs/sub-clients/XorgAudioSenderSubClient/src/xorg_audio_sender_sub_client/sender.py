"""AudioSenderSubClient — capture audio et envoi au BusInput."""

import asyncio
import logging
from enum import StrEnum

from xorg_client_sdk import BaseSenderSubClient

logger = logging.getLogger(__name__)


class ModeCapture(StrEnum):
    CONTINUOUS = "CONTINUOUS"
    PUSH_TO_TALK = "PUSH_TO_TALK"


class AudioSenderSubClient(BaseSenderSubClient):
    """Sub-client emetteur audio — capture micro + envoi au BusInput."""

    def __init__(self, mode: ModeCapture = ModeCapture.PUSH_TO_TALK, **kwargs) -> None:
        super().__init__(**kwargs)
        self._mode = mode
        self._capture = None
        self._capturing = False

    @property
    def mode(self) -> ModeCapture:
        return self._mode

    async def demarrer(self) -> None:
        await super().demarrer()
        from xorg_audio_sender_sub_client.capture import AudioCapture
        self._capture = AudioCapture()
        logger.info("AudioSender demarre en mode %s", self._mode)

    async def arreter(self) -> None:
        if self._capturing:
            self.arreter_capture()
        self._capture = None
        await super().arreter()

    def demarrer_capture(self) -> None:
        """Demarre la capture audio (PUSH_TO_TALK)."""
        if self._capture is None:
            raise RuntimeError("AudioSender non demarre")
        self._capture.demarrer()
        self._capturing = True
        logger.info("Capture audio demarree")

    def arreter_capture(self) -> bytes:
        """Arrete la capture et retourne les bytes audio."""
        if self._capture is None:
            raise RuntimeError("AudioSender non demarre")
        self._capturing = False
        audio_bytes = self._capture.arreter()
        logger.info("Capture arretee: %d bytes", len(audio_bytes))
        return audio_bytes

    async def envoyer_audio(self, audio_bytes: bytes) -> dict:
        """Envoie des bytes audio au BusInput."""
        return await self.envoyer(
            contenu="",
            modalite="AUDIO",
            payload_brut=audio_bytes,
        )

    async def capturer_et_envoyer(self) -> dict:
        """Arrete la capture en cours et envoie l'audio."""
        audio_bytes = self.arreter_capture()
        if not audio_bytes:
            logger.warning("Aucun audio capture")
            return {"status": "empty"}
        return await self.envoyer_audio(audio_bytes)
