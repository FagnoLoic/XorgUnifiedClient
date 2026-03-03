"""Tests pour CacheFichierAudio."""

from xorg_audio_interpretor_sub_client.cache import CacheFichierAudio


class TestCache:
    def test_sauvegarder_et_lire(self, tmp_path):
        cache = CacheFichierAudio(str(tmp_path))
        cache.sauvegarder("test.wav", b"data")
        assert cache.existe("test.wav")
        assert cache.lire("test.wav") == b"data"

    def test_fichier_inexistant(self, tmp_path):
        cache = CacheFichierAudio(str(tmp_path))
        assert not cache.existe("nope.wav")
        assert cache.lire("nope.wav") is None
