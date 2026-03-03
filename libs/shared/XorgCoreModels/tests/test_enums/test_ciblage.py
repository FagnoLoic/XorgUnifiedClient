import json
from enum import StrEnum

from xorg_core_models.enums.ciblage import ModeCiblage


class TestModeCiblage:
    def test_est_str_enum(self):
        assert issubclass(ModeCiblage, StrEnum)

    def test_valeurs(self):
        assert ModeCiblage.MEME_HOST == "MEME_HOST"
        assert ModeCiblage.LISTE == "LISTE"
        assert ModeCiblage.PLAGE_IP == "PLAGE_IP"
        assert ModeCiblage.LIEU == "LIEU"
        assert ModeCiblage.BROADCAST == "BROADCAST"

    def test_nombre_membres(self):
        assert len(ModeCiblage) == 5

    def test_serialisation_json(self):
        val = ModeCiblage.MEME_HOST
        serialise = json.dumps(val)
        assert json.loads(serialise) == "MEME_HOST"

    def test_creation_depuis_valeur(self):
        assert ModeCiblage("MEME_HOST") is ModeCiblage.MEME_HOST
        assert ModeCiblage("LISTE") is ModeCiblage.LISTE
        assert ModeCiblage("PLAGE_IP") is ModeCiblage.PLAGE_IP
        assert ModeCiblage("LIEU") is ModeCiblage.LIEU
        assert ModeCiblage("BROADCAST") is ModeCiblage.BROADCAST
