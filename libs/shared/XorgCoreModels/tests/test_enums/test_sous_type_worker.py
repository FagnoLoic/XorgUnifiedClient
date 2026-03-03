"""Tests pour l'enum SousTypeWorker."""

import json
from enum import StrEnum

from xorg_core_models.enums.sous_type_worker import SousTypeWorker


class TestSousTypeWorker:
    def test_est_str_enum(self):
        assert issubclass(SousTypeWorker, StrEnum)

    def test_valeurs(self):
        assert SousTypeWorker.SEPARATEUR == "SEPARATEUR"
        assert SousTypeWorker.CLASSIFICATEUR == "CLASSIFICATEUR"
        assert SousTypeWorker.TRANSCODEUR == "TRANSCODEUR"

    def test_nombre_membres(self):
        assert len(SousTypeWorker) == 3

    def test_serialisation_json(self):
        val = SousTypeWorker.SEPARATEUR
        serialise = json.dumps(val)
        assert json.loads(serialise) == "SEPARATEUR"

    def test_creation_depuis_valeur(self):
        assert SousTypeWorker("SEPARATEUR") is SousTypeWorker.SEPARATEUR
        assert SousTypeWorker("CLASSIFICATEUR") is SousTypeWorker.CLASSIFICATEUR
        assert SousTypeWorker("TRANSCODEUR") is SousTypeWorker.TRANSCODEUR
