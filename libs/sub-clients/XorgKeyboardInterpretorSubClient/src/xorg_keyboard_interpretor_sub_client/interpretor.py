"""KeyboardInterpretorSubClient — simule des frappes clavier."""

import logging
from xorg_client_sdk import BaseInterpretorSubClient

logger = logging.getLogger(__name__)


class KeyboardInterpretorSubClient(BaseInterpretorSubClient):
    """Sub-client interpreteur clavier — simule des frappes via pyautogui."""

    def traiter_commande(self, body: dict) -> dict:
        """Extrait le contenu et simule les frappes clavier."""
        contenu = body.get("contenu", "")
        if not contenu:
            logger.debug("Commande clavier vide, ignoree")
            return {"status": "ok"}

        try:
            import pyautogui
            pyautogui.typewrite(contenu, interval=0.02)
            logger.info("Frappes simulees: %d caracteres", len(contenu))
        except Exception as exc:
            logger.error("Erreur simulation clavier: %s", exc)
            return {"status": "error", "detail": str(exc)}

        return {"status": "ok"}
