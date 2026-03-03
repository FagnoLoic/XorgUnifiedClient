import json
from enum import StrEnum

from xorg_core_models.enums.session import StatutSession


class TestStatutSession:
    def test_est_str_enum(self):
        assert issubclass(StatutSession, StrEnum)

    def test_valeurs(self):
        assert StatutSession.CONNECTE == "CONNECTE"
        assert StatutSession.DECONNECTE == "DECONNECTE"
        assert StatutSession.INACTIF == "INACTIF"

    def test_nombre_membres(self):
        assert len(StatutSession) == 3

    def test_serialisation_json(self):
        val = StatutSession.CONNECTE
        serialise = json.dumps(val)
        assert json.loads(serialise) == "CONNECTE"

    def test_creation_depuis_valeur(self):
        assert StatutSession("CONNECTE") is StatutSession.CONNECTE
        assert StatutSession("DECONNECTE") is StatutSession.DECONNECTE
        assert StatutSession("INACTIF") is StatutSession.INACTIF
