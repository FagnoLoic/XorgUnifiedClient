import json
from enum import StrEnum

from xorg_core_models.enums.arbre import EtatInstance, TypeMemoire


class TestEtatInstance:
    def test_est_str_enum(self):
        assert issubclass(EtatInstance, StrEnum)

    def test_valeurs(self):
        assert EtatInstance.RUN == "RUN"
        assert EtatInstance.BROUILLON == "BROUILLON"

    def test_nombre_membres(self):
        assert len(EtatInstance) == 2

    def test_serialisation_json(self):
        val = EtatInstance.RUN
        serialise = json.dumps(val)
        assert json.loads(serialise) == "RUN"

    def test_creation_depuis_valeur(self):
        assert EtatInstance("RUN") is EtatInstance.RUN
        assert EtatInstance("BROUILLON") is EtatInstance.BROUILLON


class TestTypeMemoire:
    def test_est_str_enum(self):
        assert issubclass(TypeMemoire, StrEnum)

    def test_valeurs(self):
        assert TypeMemoire.LONGUE == "LONGUE"
        assert TypeMemoire.COURTE == "COURTE"
        assert TypeMemoire.TRAVAIL == "TRAVAIL"

    def test_nombre_membres(self):
        assert len(TypeMemoire) == 3

    def test_serialisation_json(self):
        val = TypeMemoire.COURTE
        serialise = json.dumps(val)
        assert json.loads(serialise) == "COURTE"

    def test_creation_depuis_valeur(self):
        assert TypeMemoire("LONGUE") is TypeMemoire.LONGUE
        assert TypeMemoire("COURTE") is TypeMemoire.COURTE
        assert TypeMemoire("TRAVAIL") is TypeMemoire.TRAVAIL
