"""Tests pour les modeles CommandeInput et ContexteCommande."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from xorg_core_models.enums import (
    Classification,
    ModaliteType,
    Priorite,
    SourceOrigine,
)
from xorg_core_models.models.commande_input import CommandeInput, ContexteCommande


class TestContexteCommande:
    def test_creation(self):
        """Creation avec les champs requis."""
        ctx = ContexteCommande(
            profil_id="profil-01",
            lieu_id="lieu-01",
        )

        assert ctx.profil_id == "profil-01"
        assert ctx.lieu_id == "lieu-01"

    def test_defaults(self):
        """Les valeurs par defaut sont correctes."""
        ctx = ContexteCommande(profil_id="p1", lieu_id="l1")

        assert ctx.etat_machine is None
        assert ctx.metadata == {}

    def test_creation_complete(self):
        """Creation avec tous les champs remplis."""
        ctx = ContexteCommande(
            profil_id="profil-02",
            lieu_id="lieu-02",
            etat_machine="idle",
            metadata={"cle": "valeur"},
        )

        assert ctx.etat_machine == "idle"
        assert ctx.metadata == {"cle": "valeur"}

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        ctx = ContexteCommande(
            profil_id="p1",
            lieu_id="l1",
            etat_machine="actif",
            metadata={"x": 42},
        )

        json_str = ctx.model_dump_json()
        restaure = ContexteCommande.model_validate_json(json_str)

        assert restaure.profil_id == "p1"
        assert restaure.lieu_id == "l1"
        assert restaure.etat_machine == "actif"
        assert restaure.metadata == {"x": 42}

    def test_strip_whitespace(self):
        """Les espaces autour des chaines sont supprimes."""
        ctx = ContexteCommande(
            profil_id="  p1  ",
            lieu_id="  l1  ",
            etat_machine="  idle  ",
        )

        assert ctx.profil_id == "p1"
        assert ctx.lieu_id == "l1"
        assert ctx.etat_machine == "idle"


class TestCommandeInput:
    def _make_commande(self, **overrides):
        """Helper pour creer une CommandeInput avec des valeurs valides."""
        defaults = {
            "source_id": "client-01",
            "source_type": SourceOrigine.CLIENT,
            "modalite": ModaliteType.AUDIO,
            "classification": Classification.FSM,
            "confiance": 0.95,
            "contenu": "allume la lumiere",
            "session_id": uuid4(),
            "contexte": ContexteCommande(profil_id="p1", lieu_id="l1"),
            "priorite": Priorite.NORMALE,
        }
        defaults.update(overrides)
        return CommandeInput(**defaults)

    def test_creation(self):
        """Creation avec les champs requis."""
        session_id = uuid4()
        ctx = ContexteCommande(profil_id="p1", lieu_id="l1")

        cmd = CommandeInput(
            source_id="client-01",
            source_type=SourceOrigine.CLIENT,
            modalite=ModaliteType.AUDIO,
            classification=Classification.FSM,
            confiance=0.95,
            contenu="allume la lumiere",
            session_id=session_id,
            contexte=ctx,
            priorite=Priorite.NORMALE,
        )

        assert isinstance(cmd.id, UUID)
        assert isinstance(cmd.timestamp, datetime)
        assert cmd.source_id == "client-01"
        assert cmd.source_type is SourceOrigine.CLIENT
        assert cmd.modalite is ModaliteType.AUDIO
        assert cmd.classification is Classification.FSM
        assert cmd.confiance == 0.95
        assert cmd.contenu == "allume la lumiere"
        assert cmd.session_id == session_id
        assert cmd.contexte.profil_id == "p1"
        assert cmd.priorite is Priorite.NORMALE

    def test_defaults(self):
        """Les valeurs par defaut sont correctes."""
        cmd = self._make_commande()

        assert isinstance(cmd.id, UUID)
        assert isinstance(cmd.timestamp, datetime)
        assert cmd.intention is None
        assert cmd.trace == []

    def test_creation_complete(self):
        """Creation avec tous les champs remplis."""
        uid = uuid4()
        now = datetime.now(timezone.utc)
        session_id = uuid4()

        cmd = CommandeInput(
            id=uid,
            timestamp=now,
            source_id="src-01",
            source_type=SourceOrigine.INTERNAL,
            modalite=ModaliteType.KEYBOARD,
            classification=Classification.SLM,
            confiance=0.5,
            contenu="texte libre",
            intention="recherche",
            session_id=session_id,
            contexte=ContexteCommande(
                profil_id="p2", lieu_id="l2", etat_machine="actif"
            ),
            priorite=Priorite.HAUTE,
            trace=["etape1", "etape2"],
        )

        assert cmd.id == uid
        assert cmd.timestamp == now
        assert cmd.intention == "recherche"
        assert cmd.trace == ["etape1", "etape2"]

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        uid = uuid4()
        now = datetime.now(timezone.utc)
        session_id = uuid4()

        cmd = CommandeInput(
            id=uid,
            timestamp=now,
            source_id="src-01",
            source_type=SourceOrigine.CLIENT,
            modalite=ModaliteType.AUDIO,
            classification=Classification.FSM,
            confiance=0.85,
            contenu="test serde",
            intention="commande",
            session_id=session_id,
            contexte=ContexteCommande(profil_id="p1", lieu_id="l1"),
            priorite=Priorite.BASSE,
            trace=["trace1"],
        )

        json_str = cmd.model_dump_json()
        restaure = CommandeInput.model_validate_json(json_str)

        assert restaure.id == uid
        assert restaure.timestamp == now
        assert restaure.source_id == "src-01"
        assert restaure.source_type is SourceOrigine.CLIENT
        assert restaure.modalite is ModaliteType.AUDIO
        assert restaure.classification is Classification.FSM
        assert restaure.confiance == 0.85
        assert restaure.contenu == "test serde"
        assert restaure.intention == "commande"
        assert restaure.session_id == session_id
        assert restaure.contexte.profil_id == "p1"
        assert restaure.priorite is Priorite.BASSE
        assert restaure.trace == ["trace1"]

    def test_immutabilite_frozen(self):
        """frozen=True empeche la modification des champs."""
        cmd = self._make_commande()

        with pytest.raises(ValidationError):
            cmd.contenu = "modifie"

    def test_immutabilite_champ_enum(self):
        """frozen=True empeche la modification des champs enum."""
        cmd = self._make_commande()

        with pytest.raises(ValidationError):
            cmd.priorite = Priorite.HAUTE

    def test_confiance_borne_inferieure(self):
        """confiance doit etre >= 0."""
        with pytest.raises(ValidationError):
            self._make_commande(confiance=-0.1)

    def test_confiance_borne_superieure(self):
        """confiance doit etre <= 1."""
        with pytest.raises(ValidationError):
            self._make_commande(confiance=1.1)

    def test_confiance_bornes_exactes(self):
        """confiance accepte 0.0 et 1.0."""
        cmd_min = self._make_commande(confiance=0.0)
        cmd_max = self._make_commande(confiance=1.0)

        assert cmd_min.confiance == 0.0
        assert cmd_max.confiance == 1.0

    def test_strict_rejette_string_pour_enum(self):
        """strict=True empeche de passer des strings pour les enums."""
        with pytest.raises(ValidationError):
            CommandeInput(
                source_id="src",
                source_type="CLIENT",  # type: ignore[arg-type]
                modalite=ModaliteType.AUDIO,
                classification=Classification.FSM,
                confiance=0.5,
                contenu="test",
                session_id=uuid4(),
                contexte=ContexteCommande(profil_id="p1", lieu_id="l1"),
                priorite=Priorite.NORMALE,
            )

    def test_strict_rejette_string_pour_uuid(self):
        """strict=True empeche de passer une string pour session_id."""
        with pytest.raises(ValidationError):
            CommandeInput(
                source_id="src",
                source_type=SourceOrigine.CLIENT,
                modalite=ModaliteType.AUDIO,
                classification=Classification.FSM,
                confiance=0.5,
                contenu="test",
                session_id="12345678-1234-1234-1234-123456789abc",  # type: ignore[arg-type]
                contexte=ContexteCommande(profil_id="p1", lieu_id="l1"),
                priorite=Priorite.NORMALE,
            )

    def test_payload_brut_absent_par_defaut(self):
        """payload_brut est None par defaut."""
        cmd = self._make_commande()
        assert cmd.payload_brut is None

    def test_payload_brut_bytes(self):
        """payload_brut accepte des bytes."""
        audio = b"\x00\x01\x02\x03"
        cmd = self._make_commande(payload_brut=audio)
        assert cmd.payload_brut == audio

    def test_payload_brut_serialisation_json(self):
        """payload_brut est serialise en base64 dans JSON et restaure."""
        audio = b"audio_data_brut"
        cmd = self._make_commande(payload_brut=audio)
        json_str = cmd.model_dump_json()
        restaure = CommandeInput.model_validate_json(json_str)
        assert restaure.payload_brut == audio

    def test_creation_sans_classification_ni_confiance(self):
        """Creation avec classification et confiance a None."""
        cmd = self._make_commande(classification=None, confiance=None)

        assert cmd.classification is None
        assert cmd.confiance is None

    def test_serialisation_json_sans_classification(self):
        """Aller-retour JSON avec classification et confiance a None."""
        cmd = self._make_commande(classification=None, confiance=None)

        json_str = cmd.model_dump_json()
        restaure = CommandeInput.model_validate_json(json_str)

        assert restaure.classification is None
        assert restaure.confiance is None
        assert restaure.contenu == "allume la lumiere"

    def test_id_unique_par_defaut(self):
        """Deux commandes sans id explicite ont des ids differents."""
        cmd1 = self._make_commande()
        cmd2 = self._make_commande()

        assert cmd1.id != cmd2.id

    def test_match_absent_par_defaut(self):
        """match est None par defaut."""
        cmd = self._make_commande()
        assert cmd.match is None

    def test_match_valide(self):
        """match accepte un float entre 0 et 1."""
        cmd = self._make_commande(match=0.85)
        assert cmd.match == 0.85

    def test_match_bornes_exactes(self):
        """match accepte 0.0 et 1.0."""
        cmd_min = self._make_commande(match=0.0)
        cmd_max = self._make_commande(match=1.0)
        assert cmd_min.match == 0.0
        assert cmd_max.match == 1.0

    def test_match_borne_inferieure(self):
        """match doit etre >= 0."""
        with pytest.raises(ValidationError):
            self._make_commande(match=-0.1)

    def test_match_borne_superieure(self):
        """match doit etre <= 1."""
        with pytest.raises(ValidationError):
            self._make_commande(match=1.1)

    def test_nb_decoupages_absent_par_defaut(self):
        """nb_decoupages est None par defaut."""
        cmd = self._make_commande()
        assert cmd.nb_decoupages is None

    def test_decoupages_absent_par_defaut(self):
        """decoupages est None par defaut."""
        cmd = self._make_commande()
        assert cmd.decoupages is None

    def test_decoupages_reconnus_absent_par_defaut(self):
        """decoupages_reconnus est None par defaut."""
        cmd = self._make_commande()
        assert cmd.decoupages_reconnus is None

    def test_creation_avec_decoupages(self):
        """Creation avec les champs de decoupage remplis."""
        cmd = self._make_commande(
            nb_decoupages=3,
            decoupages=["Allume la tele", "augmente le son", "raconte une blague"],
            decoupages_reconnus=[0, 1],
        )
        assert cmd.nb_decoupages == 3
        assert cmd.decoupages == ["Allume la tele", "augmente le son", "raconte une blague"]
        assert cmd.decoupages_reconnus == [0, 1]

    def test_serialisation_json_avec_match_et_decoupages(self):
        """Aller-retour JSON preserve match et decoupages."""
        cmd = self._make_commande(
            match=0.75,
            nb_decoupages=2,
            decoupages=["fragment1", "fragment2"],
            decoupages_reconnus=[0],
        )
        json_str = cmd.model_dump_json()
        restaure = CommandeInput.model_validate_json(json_str)

        assert restaure.match == 0.75
        assert restaure.nb_decoupages == 2
        assert restaure.decoupages == ["fragment1", "fragment2"]
        assert restaure.decoupages_reconnus == [0]

    def test_classification_non_compris(self):
        """CommandeInput accepte Classification.NON_COMPRIS."""
        cmd = self._make_commande(classification=Classification.NON_COMPRIS)
        assert cmd.classification is Classification.NON_COMPRIS

    def test_user_id_absent_par_defaut(self):
        """user_id est None par defaut."""
        cmd = self._make_commande()
        assert cmd.user_id is None

    def test_user_id_present(self):
        """user_id accepte une string."""
        cmd = self._make_commande(user_id="user-42")
        assert cmd.user_id == "user-42"

    def test_commande_input_design_id_absent_par_defaut(self):
        """commande_input_design_id est None par defaut."""
        cmd = self._make_commande()
        assert cmd.commande_input_design_id is None

    def test_commande_input_design_id_present(self):
        """commande_input_design_id accepte une string."""
        cmd = self._make_commande(commande_input_design_id="ci-design-1")
        assert cmd.commande_input_design_id == "ci-design-1"

    def test_serialisation_json_avec_user_id_et_design_id(self):
        """Aller-retour JSON preserve user_id et commande_input_design_id."""
        cmd = self._make_commande(
            user_id="user-1",
            commande_input_design_id="ci-42",
        )
        json_str = cmd.model_dump_json()
        restaure = CommandeInput.model_validate_json(json_str)
        assert restaure.user_id == "user-1"
        assert restaure.commande_input_design_id == "ci-42"
