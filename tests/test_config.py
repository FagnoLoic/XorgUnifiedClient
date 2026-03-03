"""Tests pour la configuration."""

from xorg_unified_client.config import ConfigUnifiedClient, charger_config


class TestConfig:
    def test_defaults(self):
        config = ConfigUnifiedClient()
        assert config.client.id == "unified-client-1"
        assert config.auth.url == "http://localhost:8006"
        assert config.callback.port_base == 9000

    def test_charger_config_sans_fichier(self, tmp_path):
        config = charger_config(tmp_path / "inexistant.toml")
        assert config.client.id == "unified-client-1"
