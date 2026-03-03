import json
from enum import StrEnum

from xorg_core_models.enums.classification import Classification, Priorite


class TestClassification:
    def test_est_str_enum(self):
        assert issubclass(Classification, StrEnum)

    def test_valeurs(self):
        assert Classification.FSM == "FSM"
        assert Classification.SLM == "SLM"
        assert Classification.BRUIT == "BRUIT"
        assert Classification.NON_COMPRIS == "NON_COMPRIS"

    def test_nombre_membres(self):
        assert len(Classification) == 4

    def test_serialisation_json(self):
        val = Classification.FSM
        serialise = json.dumps(val)
        assert json.loads(serialise) == "FSM"

    def test_creation_depuis_valeur(self):
        assert Classification("FSM") is Classification.FSM
        assert Classification("SLM") is Classification.SLM
        assert Classification("BRUIT") is Classification.BRUIT
        assert Classification("NON_COMPRIS") is Classification.NON_COMPRIS


class TestPriorite:
    def test_est_str_enum(self):
        assert issubclass(Priorite, StrEnum)

    def test_valeurs(self):
        assert Priorite.HAUTE == "HAUTE"
        assert Priorite.NORMALE == "NORMALE"
        assert Priorite.BASSE == "BASSE"

    def test_nombre_membres(self):
        assert len(Priorite) == 3

    def test_serialisation_json(self):
        val = Priorite.HAUTE
        serialise = json.dumps(val)
        assert json.loads(serialise) == "HAUTE"

    def test_creation_depuis_valeur(self):
        assert Priorite("HAUTE") is Priorite.HAUTE
        assert Priorite("NORMALE") is Priorite.NORMALE
        assert Priorite("BASSE") is Priorite.BASSE
