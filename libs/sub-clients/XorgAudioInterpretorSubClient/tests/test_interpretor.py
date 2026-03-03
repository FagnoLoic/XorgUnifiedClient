"""Tests pour AudioInterpretorSubClient."""

from unittest.mock import patch, MagicMock

from xorg_audio_interpretor_sub_client.interpretor import AudioInterpretorSubClient


class TestAudioInterpretor:
    def test_creation(self, tmp_path):
        interp = AudioInterpretorSubClient(
            client_id="audio-interp-1",
            callback_port=9002,
            cache_dir=str(tmp_path),
        )
        assert interp.callback_port == 9002

    @patch.object(AudioInterpretorSubClient, "_lecteur")
    def test_payload_brut_joue(self, mock_lecteur, tmp_path):
        interp = AudioInterpretorSubClient(
            client_id="audio-interp-1",
            cache_dir=str(tmp_path),
        )
        interp._lecteur = MagicMock()

        import base64
        wav = b"RIFF fake wav"
        body = {"payload_brut": base64.b64encode(wav).decode(), "classification": "SLM"}
        result = interp.traiter_commande(body)

        assert result["status"] == "ok"
        interp._lecteur.jouer_bytes.assert_called_once()

    def test_fsm_missing_file(self, tmp_path):
        interp = AudioInterpretorSubClient(
            client_id="audio-interp-1",
            cache_dir=str(tmp_path),
        )
        body = {"contenu": "bienvenue.wav", "classification": "FSM"}
        result = interp.traiter_commande(body)

        assert result["status"] == "missing_file"
        assert result["fichier"] == "bienvenue.wav"

    def test_fsm_cache_hit(self, tmp_path):
        # Pre-remplir le cache
        (tmp_path / "bienvenue.wav").write_bytes(b"RIFF fake")

        interp = AudioInterpretorSubClient(
            client_id="audio-interp-1",
            cache_dir=str(tmp_path),
        )
        interp._lecteur = MagicMock()

        body = {"contenu": "bienvenue.wav", "classification": "FSM"}
        result = interp.traiter_commande(body)

        assert result["status"] == "ok"
        interp._lecteur.jouer_bytes.assert_called_once()

    def test_commande_vide(self, tmp_path):
        interp = AudioInterpretorSubClient(
            client_id="audio-interp-1",
            cache_dir=str(tmp_path),
        )
        result = interp.traiter_commande({})
        assert result["status"] == "ok"
