"""Popup de saisie texte pour le hotkey clavier."""

import logging

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLineEdit, QPushButton, QLabel
from PyQt6.QtCore import Qt, pyqtSignal

logger = logging.getLogger(__name__)


class KeyboardPopup(QDialog):
    """Popup de saisie texte, declenchee par le hotkey Ctrl+Shift+X."""

    texte_soumis = pyqtSignal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("XorgAssiste — Commande")
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
        self.setMinimumWidth(400)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        label = QLabel("Entrez votre commande :")
        layout.addWidget(label)

        self._input = QLineEdit()
        self._input.setPlaceholderText("Tapez ici...")
        self._input.returnPressed.connect(self._soumettre)
        layout.addWidget(self._input)

        btn = QPushButton("Envoyer")
        btn.clicked.connect(self._soumettre)
        layout.addWidget(btn)

    def _soumettre(self) -> None:
        texte = self._input.text().strip()
        if texte:
            self.texte_soumis.emit(texte)
            self._input.clear()
            self.hide()

    def afficher(self) -> None:
        """Affiche le popup et focus l'input."""
        self._input.clear()
        self.show()
        self.activateWindow()
        self._input.setFocus()
