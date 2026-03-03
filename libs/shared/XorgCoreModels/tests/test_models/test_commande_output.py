"""Tests pour les modeles CommandeOutput et Destination."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import ValidationError

from xorg_core_models.enums import Classification, ModaliteType, Priorite
from xorg_core_models.models.commande_output import CommandeOutput, Destination


class TestDestination:
    def test_creation(self):
        """Creation avec les champs requis."""
        dest = Destination(
            client_id="client-01",
            modalite=ModaliteType.AUDIO,
        )

        assert dest.client_id == "client-01"
        assert dest.modalite is ModaliteType.AUDIO

    def test_defaults(self):
        """endpoint est None par defaut."""
        dest = Destination(
            client_id="c1",
            modalite=ModaliteType.KEYBOARD,
        )

        assert dest.endpoint is None

    def test_creation_complete(self):
        """Creation avec tous les champs remplis."""
        dest = Destination(
            client_id="client-02",
            modalite=ModaliteType.AUDIO,
            endpoint="ws://localhost:8080/audio",
        )

        assert dest.endpoint == "ws://localhost:8080/audio"

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        dest = Destination(
            client_id="c1",
            modalite=ModaliteType.KEYBOARD,
            endpoint="http://localhost/kb",
        )

        json_str = dest.model_dump_json()
        restaure = Destination.model_validate_json(json_str)

        assert restaure.client_id == "c1"
        assert restaure.modalite is ModaliteType.KEYBOARD
        assert restaure.endpoint == "http://localhost/kb"

    def test_strip_whitespace(self):
        """Les espaces autour des chaines sont supprimes."""
        dest = Destination(
            client_id="  c1  ",
            modalite=ModaliteType.AUDIO,
            endpoint="  http://example.com  ",
        )

        assert dest.client_id == "c1"
        assert dest.endpoint == "http://example.com"

    def test_strict_rejette_string_pour_enum(self):
        """strict=True empeche de passer une string pour modalite."""
        try:
            Destination(
                client_id="c1",
                modalite="AUDIO",  # type: ignore[arg-type]
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass


class TestCommandeOutput:
    def _make_commande_output(self, **overrides):
        """Helper pour creer une CommandeOutput avec des valeurs valides."""
        defaults = {
            "commande_input_id": uuid4(),
            "session_id": uuid4(),
            "modalite_cible": ModaliteType.AUDIO,
            "classification": Classification.FSM,
            "contenu": "Lumiere allumee",
            "priorite": Priorite.NORMALE,
        }
        defaults.update(overrides)
        return CommandeOutput(**defaults)

    def test_creation(self):
        """Creation avec les champs requis."""
        input_id = uuid4()
        session_id = uuid4()

        cmd = CommandeOutput(
            commande_input_id=input_id,
            session_id=session_id,
            modalite_cible=ModaliteType.AUDIO,
            classification=Classification.FSM,
            contenu="Reponse vocale",
            priorite=Priorite.NORMALE,
        )

        assert isinstance(cmd.id, UUID)
        assert isinstance(cmd.timestamp, datetime)
        assert cmd.commande_input_id == input_id
        assert cmd.session_id == session_id
        assert cmd.modalite_cible is ModaliteType.AUDIO
        assert cmd.classification is Classification.FSM
        assert cmd.contenu == "Reponse vocale"
        assert cmd.priorite is Priorite.NORMALE

    def test_defaults(self):
        """Les valeurs par defaut sont correctes."""
        cmd = self._make_commande_output()

        assert isinstance(cmd.id, UUID)
        assert isinstance(cmd.timestamp, datetime)
        assert cmd.user_id is None
        assert cmd.intention is None
        assert cmd.parametres == {}
        assert cmd.metadata == {}
        assert cmd.destinations == []
        assert cmd.persona_id is None
        assert cmd.instance_id is None
        assert cmd.trace == []

    def test_creation_complete(self):
        """Creation avec tous les champs remplis."""
        uid = uuid4()
        now = datetime.now(timezone.utc)
        input_id = uuid4()
        session_id = uuid4()
        persona_id = uuid4()
        instance_id = uuid4()

        dest = Destination(
            client_id="c1",
            modalite=ModaliteType.AUDIO,
            endpoint="ws://localhost:9000",
        )

        cmd = CommandeOutput(
            id=uid,
            timestamp=now,
            user_id="user-42",
            commande_input_id=input_id,
            session_id=session_id,
            modalite_cible=ModaliteType.KEYBOARD,
            classification=Classification.SLM,
            intention="repondre",
            contenu="Texte a afficher",
            parametres={"format": "bold"},
            metadata={"source": "test"},
            destinations=[dest],
            priorite=Priorite.HAUTE,
            persona_id=persona_id,
            instance_id=instance_id,
            trace=["interpretor", "output"],
        )

        assert cmd.id == uid
        assert cmd.timestamp == now
        assert cmd.user_id == "user-42"
        assert cmd.classification is Classification.SLM
        assert cmd.intention == "repondre"
        assert cmd.parametres == {"format": "bold"}
        assert cmd.metadata == {"source": "test"}
        assert len(cmd.destinations) == 1
        assert cmd.destinations[0].client_id == "c1"
        assert cmd.persona_id == persona_id
        assert cmd.instance_id == instance_id
        assert cmd.trace == ["interpretor", "output"]

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        uid = uuid4()
        now = datetime.now(timezone.utc)
        input_id = uuid4()
        session_id = uuid4()
        persona_id = uuid4()

        dest = Destination(
            client_id="c1",
            modalite=ModaliteType.AUDIO,
        )

        cmd = CommandeOutput(
            id=uid,
            timestamp=now,
            user_id="u1",
            commande_input_id=input_id,
            session_id=session_id,
            modalite_cible=ModaliteType.AUDIO,
            classification=Classification.FSM,
            intention="confirmer",
            contenu="Hello",
            parametres={"vitesse": 1.0},
            destinations=[dest],
            priorite=Priorite.BASSE,
            persona_id=persona_id,
            trace=["t1"],
        )

        json_str = cmd.model_dump_json()
        restaure = CommandeOutput.model_validate_json(json_str)

        assert restaure.id == uid
        assert restaure.timestamp == now
        assert restaure.user_id == "u1"
        assert restaure.commande_input_id == input_id
        assert restaure.session_id == session_id
        assert restaure.modalite_cible is ModaliteType.AUDIO
        assert restaure.classification is Classification.FSM
        assert restaure.intention == "confirmer"
        assert restaure.contenu == "Hello"
        assert restaure.parametres == {"vitesse": 1.0}
        assert len(restaure.destinations) == 1
        assert restaure.destinations[0].client_id == "c1"
        assert restaure.priorite is Priorite.BASSE
        assert restaure.persona_id == persona_id
        assert restaure.trace == ["t1"]

    def test_id_unique_par_defaut(self):
        """Deux commandes sans id explicite ont des ids differents."""
        cmd1 = self._make_commande_output()
        cmd2 = self._make_commande_output()

        assert cmd1.id != cmd2.id

    def test_timestamp_utc(self):
        """Le timestamp par defaut est en UTC."""
        cmd = self._make_commande_output()

        assert cmd.timestamp.tzinfo is not None
        assert cmd.timestamp.tzinfo == timezone.utc

    def test_strip_whitespace(self):
        """Les espaces autour des chaines sont supprimes."""
        cmd = self._make_commande_output(
            contenu="  Hello  ",
        )

        assert cmd.contenu == "Hello"

    def test_strict_rejette_string_pour_uuid(self):
        """strict=True empeche de passer une string pour les UUIDs."""
        try:
            CommandeOutput(
                commande_input_id="12345678-1234-1234-1234-123456789abc",  # type: ignore[arg-type]
                session_id=uuid4(),
                modalite_cible=ModaliteType.AUDIO,
                classification=Classification.FSM,
                contenu="test",
                priorite=Priorite.NORMALE,
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_destinations_multiples(self):
        """Plusieurs destinations sont supportees."""
        dest1 = Destination(client_id="c1", modalite=ModaliteType.AUDIO)
        dest2 = Destination(client_id="c2", modalite=ModaliteType.KEYBOARD)

        cmd = self._make_commande_output(destinations=[dest1, dest2])

        assert len(cmd.destinations) == 2
        assert cmd.destinations[0].client_id == "c1"
        assert cmd.destinations[1].client_id == "c2"

    def test_payload_brut_absent_par_defaut(self):
        """payload_brut est None par defaut."""
        cmd = self._make_commande_output()
        assert cmd.payload_brut is None

    def test_payload_brut_bytes(self):
        """payload_brut accepte des bytes."""
        audio = b"\x00\x01\x02\x03"
        cmd = self._make_commande_output(payload_brut=audio)
        assert cmd.payload_brut == audio

    def test_payload_brut_serialisation_json(self):
        """payload_brut est serialise en base64 dans JSON et restaure."""
        audio = b"audio_output_data"
        cmd = self._make_commande_output(payload_brut=audio)
        json_str = cmd.model_dump_json()
        restaure = CommandeOutput.model_validate_json(json_str)
        assert restaure.payload_brut == audio

    def test_classification_non_compris(self):
        """CommandeOutput accepte Classification.NON_COMPRIS."""
        cmd = self._make_commande_output(classification=Classification.NON_COMPRIS)
        assert cmd.classification is Classification.NON_COMPRIS
