import json
from enum import StrEnum

from xorg_core_models.enums.source import ModaliteType, SourceOrigine


class TestSourceOrigine:
    def test_est_str_enum(self):
        assert issubclass(SourceOrigine, StrEnum)

    def test_valeurs(self):
        assert SourceOrigine.CLIENT == "CLIENT"
        assert SourceOrigine.INTERNAL == "INTERNAL"

    def test_nombre_membres(self):
        assert len(SourceOrigine) == 2

    def test_serialisation_json(self):
        val = SourceOrigine.CLIENT
        serialise = json.dumps(val)
        assert json.loads(serialise) == "CLIENT"

    def test_creation_depuis_valeur(self):
        assert SourceOrigine("CLIENT") is SourceOrigine.CLIENT
        assert SourceOrigine("INTERNAL") is SourceOrigine.INTERNAL


class TestModaliteType:
    def test_est_str_enum(self):
        assert issubclass(ModaliteType, StrEnum)

    def test_valeurs(self):
        assert ModaliteType.AUDIO == "AUDIO"
        assert ModaliteType.KEYBOARD == "KEYBOARD"

    def test_nombre_membres(self):
        assert len(ModaliteType) == 2

    def test_serialisation_json(self):
        val = ModaliteType.AUDIO
        serialise = json.dumps(val)
        assert json.loads(serialise) == "AUDIO"

    def test_creation_depuis_valeur(self):
        assert ModaliteType("AUDIO") is ModaliteType.AUDIO
        assert ModaliteType("KEYBOARD") is ModaliteType.KEYBOARD
