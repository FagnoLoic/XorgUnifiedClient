"""Tests pour KeyboardInterpretorSubClient."""

from unittest.mock import patch
from xorg_keyboard_interpretor_sub_client.interpretor import KeyboardInterpretorSubClient


class TestKeyboardInterpretor:
    def test_creation(self):
        interp = KeyboardInterpretorSubClient(client_id="kb-interp-1", callback_port=9001)
        assert interp.callback_port == 9001
        assert interp.actif is False

    def test_traiter_commande_vide(self):
        interp = KeyboardInterpretorSubClient(client_id="kb-interp-1")
        result = interp.traiter_commande({"contenu": ""})
        assert result["status"] == "ok"

    @patch("xorg_keyboard_interpretor_sub_client.interpretor.pyautogui")
    def test_traiter_commande_avec_contenu(self, mock_pyautogui):
        interp = KeyboardInterpretorSubClient(client_id="kb-interp-1")
        result = interp.traiter_commande({"contenu": "hello"})
        assert result["status"] == "ok"
        mock_pyautogui.typewrite.assert_called_once_with("hello", interval=0.02)
