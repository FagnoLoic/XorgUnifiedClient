"""System tray icon pour XorgUnifiedClient."""

import logging

from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtCore import pyqtSignal, QObject

logger = logging.getLogger(__name__)


class TrayIcon(QObject):
    """Icone dans la barre des taches avec menu contextuel."""

    action_statut = pyqtSignal()
    action_arreter = pyqtSignal()
    action_quitter = pyqtSignal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._tray = QSystemTrayIcon(parent)
        self._tray.setToolTip("XorgUnifiedClient")

        menu = QMenu()
        statut_action = QAction("Statut", menu)
        statut_action.triggered.connect(self.action_statut.emit)
        menu.addAction(statut_action)

        menu.addSeparator()

        arreter_action = QAction("Arreter", menu)
        arreter_action.triggered.connect(self.action_arreter.emit)
        menu.addAction(arreter_action)

        quitter_action = QAction("Quitter", menu)
        quitter_action.triggered.connect(self.action_quitter.emit)
        menu.addAction(quitter_action)

        self._tray.setContextMenu(menu)

    def afficher(self) -> None:
        self._tray.show()

    def masquer(self) -> None:
        self._tray.hide()

    def notification(self, titre: str, message: str) -> None:
        self._tray.showMessage(titre, message, QSystemTrayIcon.MessageIcon.Information, 3000)
