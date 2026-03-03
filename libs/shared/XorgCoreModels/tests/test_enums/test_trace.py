import json
from enum import StrEnum

from xorg_core_models.enums.trace import StatutTrace


class TestStatutTrace:
    def test_est_str_enum(self):
        assert issubclass(StatutTrace, StrEnum)

    def test_valeurs(self):
        assert StatutTrace.EN_COURS == "EN_COURS"
        assert StatutTrace.TERMINE == "TERMINE"
        assert StatutTrace.ERREUR == "ERREUR"

    def test_nombre_membres(self):
        assert len(StatutTrace) == 3

    def test_serialisation_json(self):
        val = StatutTrace.EN_COURS
        serialise = json.dumps(val)
        assert json.loads(serialise) == "EN_COURS"

    def test_creation_depuis_valeur(self):
        assert StatutTrace("EN_COURS") is StatutTrace.EN_COURS
        assert StatutTrace("TERMINE") is StatutTrace.TERMINE
        assert StatutTrace("ERREUR") is StatutTrace.ERREUR
