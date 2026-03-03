"""Tests pour l'orchestrateur."""

from xorg_unified_client.config import ConfigUnifiedClient
from xorg_unified_client.orchestrateur import Orchestrateur


class TestOrchestrateurUnit:
    def test_creation(self):
        config = ConfigUnifiedClient()
        orch = Orchestrateur(config=config, user_id="user-1")
        assert len(orch.sub_clients) == 0

    def test_prochain_port(self):
        config = ConfigUnifiedClient()
        orch = Orchestrateur(config=config, user_id="user-1")
        assert orch._prochain_port() == 9000
        assert orch._prochain_port() == 9001
