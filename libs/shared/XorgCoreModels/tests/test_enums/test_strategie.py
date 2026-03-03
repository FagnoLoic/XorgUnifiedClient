import json
from enum import StrEnum

from xorg_core_models.enums.strategie import StrategieDecider


class TestStrategieDecider:
    def test_est_str_enum(self):
        assert issubclass(StrategieDecider, StrEnum)

    def test_valeurs(self):
        assert StrategieDecider.SINGLE == "SINGLE"
        assert StrategieDecider.RACE == "RACE"
        assert StrategieDecider.CONSENSUS == "CONSENSUS"
        assert StrategieDecider.FALLBACK == "FALLBACK"

    def test_nombre_membres(self):
        assert len(StrategieDecider) == 4

    def test_serialisation_json(self):
        val = StrategieDecider.SINGLE
        serialise = json.dumps(val)
        assert json.loads(serialise) == "SINGLE"

    def test_creation_depuis_valeur(self):
        assert StrategieDecider("SINGLE") is StrategieDecider.SINGLE
        assert StrategieDecider("RACE") is StrategieDecider.RACE
        assert StrategieDecider("CONSENSUS") is StrategieDecider.CONSENSUS
        assert StrategieDecider("FALLBACK") is StrategieDecider.FALLBACK
