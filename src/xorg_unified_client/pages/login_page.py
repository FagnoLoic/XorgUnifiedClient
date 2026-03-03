"""Page de login."""

import asyncio
import logging

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox,
)
from PyQt6.QtCore import Qt

from xorg_client_sdk import AuthClient, AuthError

logger = logging.getLogger(__name__)


class LoginPage(QWidget):
    """Page de connexion — username + password + bouton login."""

    def __init__(self, auth_url: str, on_login_success=None, parent=None) -> None:
        super().__init__(parent)
        self._auth_client = AuthClient(auth_url)
        self._on_login_success = on_login_success
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(16)

        titre = QLabel("XorgAssiste — Connexion")
        titre.setStyleSheet("font-size: 20px; font-weight: bold;")
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(titre)

        self._input_nom = QLineEdit()
        self._input_nom.setPlaceholderText("Nom d'utilisateur")
        self._input_nom.setMaximumWidth(300)
        layout.addWidget(self._input_nom, alignment=Qt.AlignmentFlag.AlignCenter)

        self._input_mdp = QLineEdit()
        self._input_mdp.setPlaceholderText("Mot de passe")
        self._input_mdp.setEchoMode(QLineEdit.EchoMode.Password)
        self._input_mdp.setMaximumWidth(300)
        self._input_mdp.returnPressed.connect(self._login)
        layout.addWidget(self._input_mdp, alignment=Qt.AlignmentFlag.AlignCenter)

        self._btn_login = QPushButton("Se connecter")
        self._btn_login.setMaximumWidth(300)
        self._btn_login.clicked.connect(self._login)
        layout.addWidget(self._btn_login, alignment=Qt.AlignmentFlag.AlignCenter)

        self._label_erreur = QLabel("")
        self._label_erreur.setStyleSheet("color: red;")
        self._label_erreur.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self._label_erreur)

    def _login(self) -> None:
        nom = self._input_nom.text().strip()
        mdp = self._input_mdp.text().strip()
        if not nom or not mdp:
            self._label_erreur.setText("Veuillez remplir les deux champs")
            return

        self._btn_login.setEnabled(False)
        self._label_erreur.setText("")

        asyncio.ensure_future(self._login_async(nom, mdp))

    async def _login_async(self, nom: str, mdp: str) -> None:
        try:
            result = await self._auth_client.login(nom, mdp)
            logger.info("Login reussi: %s", result.get("nom_utilisateur", nom))
            if self._on_login_success:
                self._on_login_success(result)
        except AuthError as exc:
            self._label_erreur.setText(str(exc))
        finally:
            self._btn_login.setEnabled(True)
