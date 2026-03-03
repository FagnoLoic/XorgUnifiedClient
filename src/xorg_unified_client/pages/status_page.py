"""Page de statut des sub-clients actifs."""

import logging

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QListWidget,
    QPushButton, QListWidgetItem,
)
from PyQt6.QtCore import Qt, pyqtSignal

logger = logging.getLogger(__name__)


class StatusPage(QWidget):
    """Affiche le statut des sub-clients actifs."""

    arreter_demande = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        titre = QLabel("Sub-clients actifs")
        titre.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(titre)

        self._list = QListWidget()
        layout.addWidget(self._list)

        self._btn_arreter = QPushButton("Arreter tout")
        self._btn_arreter.setStyleSheet("background-color: #dc3545; color: white; padding: 8px;")
        self._btn_arreter.clicked.connect(self.arreter_demande.emit)
        layout.addWidget(self._btn_arreter)

    def mettre_a_jour(self, sub_clients: list) -> None:
        """Met a jour la liste des sub-clients."""
        self._list.clear()
        for sc in sub_clients:
            item = QListWidgetItem(f"{sc.nom} ({sc.type})")
            self._list.addItem(item)
        if not sub_clients:
            self._list.addItem(QListWidgetItem("Aucun sub-client actif"))
