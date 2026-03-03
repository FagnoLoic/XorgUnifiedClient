"""Application principale XorgUnifiedClient."""

import asyncio
import logging
import sys

from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget
from PyQt6.QtCore import Qt

from xorg_unified_client.config import charger_config
from xorg_unified_client.orchestrateur import Orchestrateur
from xorg_unified_client.tray import TrayIcon
from xorg_unified_client.pages.login_page import LoginPage
from xorg_unified_client.pages.config_page import ConfigPage
from xorg_unified_client.pages.status_page import StatusPage
from xorg_unified_client.widgets.keyboard_popup import KeyboardPopup

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """Fenetre principale du XorgUnifiedClient."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("XorgUnifiedClient")
        self.setMinimumSize(500, 400)

        self._config = charger_config()
        self._orchestrateur: Orchestrateur | None = None
        self._user_info: dict | None = None

        # Pages empilees
        self._stack = QStackedWidget()
        self.setCentralWidget(self._stack)

        # Login page
        self._login_page = LoginPage(
            auth_url=self._config.auth.url,
            on_login_success=self._on_login_success,
        )
        self._stack.addWidget(self._login_page)

        # Config page
        self._config_page = ConfigPage(audio_mode=self._config.audio.mode)
        self._config_page.demarrer_demande.connect(self._on_demarrer)
        self._stack.addWidget(self._config_page)

        # Status page
        self._status_page = StatusPage()
        self._status_page.arreter_demande.connect(self._on_arreter)
        self._stack.addWidget(self._status_page)

        # Popup clavier
        self._keyboard_popup = KeyboardPopup()
        self._keyboard_popup.texte_soumis.connect(self._on_texte_soumis)

        # Tray icon
        self._tray = TrayIcon(self)
        self._tray.action_statut.connect(self._afficher_statut)
        self._tray.action_arreter.connect(self._on_arreter)
        self._tray.action_quitter.connect(self._quitter)

        # Commencer par la page login
        self._stack.setCurrentWidget(self._login_page)

    def _on_login_success(self, result: dict) -> None:
        """Callback apres login reussi."""
        self._user_info = result
        logger.info("Connecte en tant que %s", result.get("nom_utilisateur", "?"))
        self._stack.setCurrentWidget(self._config_page)

    def _on_demarrer(self, config: dict) -> None:
        """Demarre les sub-clients coches."""
        if self._user_info is None:
            return

        self._orchestrateur = Orchestrateur(
            config=self._config,
            user_id=self._user_info.get("id", "user-1"),
        )

        asyncio.ensure_future(self._demarrer_async(config))

    async def _demarrer_async(self, config: dict) -> None:
        await self._orchestrateur.demarrer(
            clavier_sender=config.get("clavier_sender", False),
            audio_sender=config.get("audio_sender", False),
            clavier_interpretor=config.get("clavier_interpretor", False),
            audio_interpretor=config.get("audio_interpretor", False),
        )

        self._status_page.mettre_a_jour(self._orchestrateur.sub_clients)
        self._stack.setCurrentWidget(self._status_page)

        # Minimiser en system tray
        self._tray.afficher()
        self._tray.notification("XorgAssiste", "Client demarre en arriere-plan")
        self.hide()

    def _on_arreter(self) -> None:
        """Arrete l'orchestrateur."""
        if self._orchestrateur:
            asyncio.ensure_future(self._arreter_async())

    async def _arreter_async(self) -> None:
        await self._orchestrateur.arreter()
        self._orchestrateur = None
        self._tray.masquer()
        self.show()
        self._stack.setCurrentWidget(self._config_page)

    def _afficher_statut(self) -> None:
        """Affiche la fenetre de statut."""
        if self._orchestrateur:
            self._status_page.mettre_a_jour(self._orchestrateur.sub_clients)
        self._stack.setCurrentWidget(self._status_page)
        self.show()
        self.activateWindow()

    def _on_texte_soumis(self, texte: str) -> None:
        """Envoie le texte saisi via le KeyboardSender."""
        if self._orchestrateur:
            sender = self._orchestrateur.trouver_sender("clavier")
            if sender:
                asyncio.ensure_future(sender.envoyer_texte(texte))

    def _quitter(self) -> None:
        """Quitte completement l'application."""
        if self._orchestrateur:
            asyncio.ensure_future(self._quitter_async())
        else:
            QApplication.quit()

    async def _quitter_async(self) -> None:
        await self._orchestrateur.arreter()
        QApplication.quit()


def main() -> int:
    """Point d'entree principal."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    try:
        import qasync
        loop = qasync.QEventLoop(app)
        asyncio.set_event_loop(loop)
    except ImportError:
        logger.warning("qasync non disponible, asyncio standard")
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    window = MainWindow()
    window.show()

    with loop:
        return loop.run_forever()
