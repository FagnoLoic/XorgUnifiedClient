import json
from enum import StrEnum

from xorg_core_models.enums.service import StatutService, TypeService


class TestStatutService:
    def test_est_str_enum(self):
        assert issubclass(StatutService, StrEnum)

    def test_valeurs(self):
        assert StatutService.UP == "UP"
        assert StatutService.DOWN == "DOWN"
        assert StatutService.DEGRADED == "DEGRADED"

    def test_nombre_membres(self):
        assert len(StatutService) == 3

    def test_serialisation_json(self):
        val = StatutService.UP
        serialise = json.dumps(val)
        assert json.loads(serialise) == "UP"

    def test_creation_depuis_valeur(self):
        assert StatutService("UP") is StatutService.UP
        assert StatutService("DOWN") is StatutService.DOWN
        assert StatutService("DEGRADED") is StatutService.DEGRADED


class TestTypeService:
    def test_est_str_enum(self):
        assert issubclass(TypeService, StrEnum)

    def test_valeurs(self):
        assert TypeService.DECIDER == "DECIDER"
        assert TypeService.WORKER == "WORKER"
        assert TypeService.BUS == "BUS"
        assert TypeService.GATEWAY == "GATEWAY"
        assert TypeService.INTERPRETOR == "INTERPRETOR"
        assert TypeService.CLIENT == "CLIENT"
        assert TypeService.AUTH == "AUTH"

    def test_nombre_membres(self):
        assert len(TypeService) == 8

    def test_serialisation_json(self):
        val = TypeService.DECIDER
        serialise = json.dumps(val)
        assert json.loads(serialise) == "DECIDER"

    def test_creation_depuis_valeur(self):
        assert TypeService("DECIDER") is TypeService.DECIDER
        assert TypeService("WORKER") is TypeService.WORKER
        assert TypeService("BUS") is TypeService.BUS
        assert TypeService("GATEWAY") is TypeService.GATEWAY
        assert TypeService("INTERPRETOR") is TypeService.INTERPRETOR
        assert TypeService("CLIENT") is TypeService.CLIENT
        assert TypeService("AUTH") is TypeService.AUTH
