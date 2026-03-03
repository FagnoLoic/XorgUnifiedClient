"""Page de configuration des capteurs."""

import logging

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QCheckBox,
    QComboBox, QPushButton, QLabel, QHBoxLayout,
)
from PyQt6.QtCore import Qt, pyqtSignal

logger = logging.getLogger(__name__)


class ConfigPage(QWidget):
    """Page de selection des senders/interpretors a activer."""

    demarrer_demande = pyqtSignal(dict)

    def __init__(self, audio_mode: str = "PUSH_TO_TALK", parent=None) -> None:
        super().__init__(parent)
        self._audio_mode = audio_mode
        self._setup_ui()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        titre = QLabel("Configuration des capteurs")
        titre.setStyleSheet("font-size: 18px; font-weight: bold;")
        layout.addWidget(titre)

        # Senders
        group_senders = QGroupBox("Senders (entree)")
        sender_layout = QVBoxLayout(group_senders)
        self._cb_clavier = QCheckBox("Clavier")
        self._cb_clavier.setChecked(True)
        sender_layout.addWidget(self._cb_clavier)

        audio_row = QHBoxLayout()
        self._cb_audio = QCheckBox("Audio")
        audio_row.addWidget(self._cb_audio)
        self._combo_mode = QComboBox()
        self._combo_mode.addItems(["PUSH_TO_TALK", "CONTINUOUS"])
        self._combo_mode.setCurrentText(self._audio_mode)
        audio_row.addWidget(self._combo_mode)
        sender_layout.addLayout(audio_row)
        layout.addWidget(group_senders)

        # Interpretors
        group_interps = QGroupBox("Interpretors (sortie)")
        interp_layout = QVBoxLayout(group_interps)
        self._cb_kb_interp = QCheckBox("Clavier")
        self._cb_kb_interp.setChecked(True)
        interp_layout.addWidget(self._cb_kb_interp)
        self._cb_audio_interp = QCheckBox("Audio")
        self._cb_audio_interp.setChecked(True)
        interp_layout.addWidget(self._cb_audio_interp)
        layout.addWidget(group_interps)

        # Bouton Run
        self._btn_run = QPushButton("Run")
        self._btn_run.setStyleSheet("font-size: 16px; padding: 10px;")
        self._btn_run.clicked.connect(self._on_run)
        layout.addWidget(self._btn_run)

        layout.addStretch()

    def _on_run(self) -> None:
        config = {
            "clavier_sender": self._cb_clavier.isChecked(),
            "audio_sender": self._cb_audio.isChecked(),
            "clavier_interpretor": self._cb_kb_interp.isChecked(),
            "audio_interpretor": self._cb_audio_interp.isChecked(),
            "audio_mode": self._combo_mode.currentText(),
        }
        self.demarrer_demande.emit(config)
