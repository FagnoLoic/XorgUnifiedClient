"""Tests pour BaseInterpretorSubClient."""

from xorg_client_sdk.base_interpretor import BaseInterpretorSubClient


class MockInterpretor(BaseInterpretorSubClient):
    def traiter_commande(self, body: dict) -> dict:
        return {"status": "ok", "contenu": body.get("contenu", "")}


class TestBaseInterpretor:
    def test_creation(self):
        interp = MockInterpretor(client_id="test-interp", callback_port=9100)
        assert interp._client_id == "test-interp"
        assert interp.callback_port == 9100
        assert interp.callback_endpoint == "http://localhost:9100/callback"
        assert interp.actif is False

    def test_on_callback(self):
        interp = MockInterpretor(client_id="test-interp")
        result = interp._on_callback({"contenu": "hello"})
        assert result == {"status": "ok", "contenu": "hello"}
