"""Tests pour les modeles Profil et Lieu."""

from pydantic import ValidationError

from xorg_core_models.enums import ModaliteType
from xorg_core_models.models.profil import Lieu, Profil


class TestProfil:
    def test_creation(self):
        """Creation avec tous les champs requis."""
        profil = Profil(
            id="profil-01",
            nom="Developpeur",
            modalites_actives=[ModaliteType.AUDIO],
        )

        assert profil.id == "profil-01"
        assert profil.nom == "Developpeur"
        assert profil.modalites_actives == [ModaliteType.AUDIO]

    def test_defaults(self):
        """Les dicts optionnels sont vides par defaut."""
        profil = Profil(
            id="p1",
            nom="Test",
            modalites_actives=[ModaliteType.KEYBOARD],
        )

        assert profil.config_deciders == {}
        assert profil.config_interpretor == {}
        assert profil.metadata == {}

    def test_creation_complete(self):
        """Creation avec tous les champs remplis."""
        profil = Profil(
            id="profil-02",
            nom="Admin",
            modalites_actives=[ModaliteType.AUDIO, ModaliteType.KEYBOARD],
            config_deciders={"stt": {"modele": "whisper-large"}},
            config_interpretor={"timeout": 5000},
            metadata={"equipe": "ops"},
        )

        assert profil.config_deciders == {"stt": {"modele": "whisper-large"}}
        assert profil.config_interpretor == {"timeout": 5000}
        assert profil.metadata == {"equipe": "ops"}

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        profil = Profil(
            id="profil-03",
            nom="Utilisateur",
            modalites_actives=[ModaliteType.AUDIO, ModaliteType.KEYBOARD],
            config_deciders={"cle": "valeur"},
            config_interpretor={"x": 1},
            metadata={"a": "b"},
        )

        json_str = profil.model_dump_json()
        restaure = Profil.model_validate_json(json_str)

        assert restaure.id == "profil-03"
        assert restaure.nom == "Utilisateur"
        assert restaure.modalites_actives == [
            ModaliteType.AUDIO,
            ModaliteType.KEYBOARD,
        ]
        assert restaure.config_deciders == {"cle": "valeur"}
        assert restaure.config_interpretor == {"x": 1}
        assert restaure.metadata == {"a": "b"}

    def test_strip_whitespace(self):
        """Les espaces autour des chaines sont supprimes."""
        profil = Profil(
            id="  p1  ",
            nom="  Dev  ",
            modalites_actives=[ModaliteType.AUDIO],
        )

        assert profil.id == "p1"
        assert profil.nom == "Dev"

    def test_strict_mode_rejette_string_pour_enum(self):
        """strict=True empeche de passer une string pour les enums."""
        try:
            Profil(
                id="p1",
                nom="Test",
                modalites_actives=["AUDIO"],  # type: ignore[list-item]
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_modalites_actives_liste_vide(self):
        """Une liste vide de modalites est acceptee."""
        profil = Profil(
            id="p1",
            nom="Vide",
            modalites_actives=[],
        )

        assert profil.modalites_actives == []


class TestLieu:
    def test_creation(self):
        """Creation avec tous les champs requis."""
        lieu = Lieu(
            id="lieu-01",
            nom="Bureau Principal",
            profil_defaut="profil-01",
        )

        assert lieu.id == "lieu-01"
        assert lieu.nom == "Bureau Principal"
        assert lieu.profil_defaut == "profil-01"

    def test_defaults(self):
        """Les dicts optionnels sont vides par defaut."""
        lieu = Lieu(
            id="l1",
            nom="Test",
            profil_defaut="p1",
        )

        assert lieu.contraintes == {}
        assert lieu.metadata == {}

    def test_creation_complete(self):
        """Creation avec tous les champs remplis."""
        lieu = Lieu(
            id="lieu-02",
            nom="Salle de reunion",
            profil_defaut="profil-02",
            contraintes={"volume_max": 80},
            metadata={"etage": 2},
        )

        assert lieu.contraintes == {"volume_max": 80}
        assert lieu.metadata == {"etage": 2}

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        lieu = Lieu(
            id="lieu-03",
            nom="Atelier",
            profil_defaut="profil-03",
            contraintes={"bruit": True},
            metadata={"surface_m2": 50},
        )

        json_str = lieu.model_dump_json()
        restaure = Lieu.model_validate_json(json_str)

        assert restaure.id == "lieu-03"
        assert restaure.nom == "Atelier"
        assert restaure.profil_defaut == "profil-03"
        assert restaure.contraintes == {"bruit": True}
        assert restaure.metadata == {"surface_m2": 50}

    def test_strip_whitespace(self):
        """Les espaces autour des chaines sont supprimes."""
        lieu = Lieu(
            id="  l1  ",
            nom="  Bureau  ",
            profil_defaut="  p1  ",
        )

        assert lieu.id == "l1"
        assert lieu.nom == "Bureau"
        assert lieu.profil_defaut == "p1"
