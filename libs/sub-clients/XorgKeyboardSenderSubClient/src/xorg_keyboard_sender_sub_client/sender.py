"""KeyboardSenderSubClient — envoie du texte saisi via hotkey."""

import logging
from xorg_client_sdk import BaseSenderSubClient

logger = logging.getLogger(__name__)


class KeyboardSenderSubClient(BaseSenderSubClient):
    """Sub-client emetteur clavier.

    Quand l'utilisateur appuie sur le hotkey (Ctrl+Shift+X),
    le UnifiedClient ouvre un popup texte. Le texte saisi est envoye ici.
    """

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._hotkey_listener = None

    async def envoyer_texte(self, texte: str) -> dict:
        """Envoie un texte au BusInput avec modalite=KEYBOARD."""
        return await self.envoyer(contenu=texte, modalite="KEYBOARD")
