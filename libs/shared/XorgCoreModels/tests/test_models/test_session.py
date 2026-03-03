"""Tests pour les modeles Session, SubClientInfo et DirectionSubClient."""

from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import ValidationError

from xorg_core_models.enums import ModaliteType, StatutSession
from xorg_core_models.models.session import DirectionSubClient, Session, SubClientInfo


class TestDirectionSubClient:
    def test_est_str_enum(self):
        """DirectionSubClient herite de StrEnum."""
        assert issubclass(DirectionSubClient, StrEnum)

    def test_valeurs(self):
        """Les valeurs sont correctes."""
        assert DirectionSubClient.SENDER == "SENDER"
        assert DirectionSubClient.INTERPRETOR == "INTERPRETOR"

    def test_nombre_membres(self):
        """Il y a exactement 2 membres."""
        assert len(DirectionSubClient) == 2


class TestSubClientInfo:
    def test_creation(self):
        """Creation avec tous les champs requis."""
        sub = SubClientInfo(
            modalite=ModaliteType.AUDIO,
            direction=DirectionSubClient.SENDER,
            endpoint="ws://localhost:8000/audio",
            statut=StatutSession.CONNECTE,
        )

        assert sub.modalite is ModaliteType.AUDIO
        assert sub.direction is DirectionSubClient.SENDER
        assert sub.endpoint == "ws://localhost:8000/audio"
        assert sub.statut is StatutSession.CONNECTE

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        sub = SubClientInfo(
            modalite=ModaliteType.KEYBOARD,
            direction=DirectionSubClient.INTERPRETOR,
            endpoint="http://localhost:9000/kb",
            statut=StatutSession.INACTIF,
        )

        json_str = sub.model_dump_json()
        restaure = SubClientInfo.model_validate_json(json_str)

        assert restaure.modalite is ModaliteType.KEYBOARD
        assert restaure.direction is DirectionSubClient.INTERPRETOR
        assert restaure.endpoint == "http://localhost:9000/kb"
        assert restaure.statut is StatutSession.INACTIF

    def test_strip_whitespace(self):
        """Les espaces autour des chaines sont supprimes."""
        sub = SubClientInfo(
            modalite=ModaliteType.AUDIO,
            direction=DirectionSubClient.SENDER,
            endpoint="  ws://localhost:8000  ",
            statut=StatutSession.CONNECTE,
        )

        assert sub.endpoint == "ws://localhost:8000"

    def test_strict_rejette_string_pour_enum(self):
        """strict=True empeche de passer des strings pour les enums."""
        try:
            SubClientInfo(
                modalite="AUDIO",  # type: ignore[arg-type]
                direction=DirectionSubClient.SENDER,
                endpoint="ws://localhost",
                statut=StatutSession.CONNECTE,
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass


class TestSession:
    def _make_session(self, **overrides):
        """Helper pour creer une Session avec des valeurs valides."""
        defaults = {
            "client_host": "192.168.1.10",
            "client_id": "machine-bureau-01",
            "profil_id": "profil-dev",
        }
        defaults.update(overrides)
        return Session(**defaults)

    def test_creation(self):
        """Creation avec les champs requis."""
        session = Session(
            client_host="192.168.1.10",
            client_id="machine-01",
            profil_id="profil-01",
        )

        assert isinstance(session.id, UUID)
        assert session.client_host == "192.168.1.10"
        assert session.client_id == "machine-01"
        assert session.profil_id == "profil-01"

    def test_defaults(self):
        """Les valeurs par defaut sont correctes."""
        session = self._make_session()

        assert isinstance(session.id, UUID)
        assert session.sub_clients == []
        assert session.lieu_id is None
        assert isinstance(session.timestamp_connexion, datetime)
        assert isinstance(session.timestamp_activite, datetime)
        assert session.metadata == {}

    def test_creation_complete(self):
        """Creation avec tous les champs remplis."""
        uid = uuid4()
        now = datetime.now(timezone.utc)

        sub = SubClientInfo(
            modalite=ModaliteType.AUDIO,
            direction=DirectionSubClient.SENDER,
            endpoint="ws://localhost:8000/audio",
            statut=StatutSession.CONNECTE,
        )

        session = Session(
            id=uid,
            client_host="10.0.0.1",
            client_id="machine-02",
            sub_clients=[sub],
            profil_id="profil-admin",
            lieu_id="bureau-02",
            timestamp_connexion=now,
            timestamp_activite=now,
            metadata={"os": "linux"},
        )

        assert session.id == uid
        assert session.client_host == "10.0.0.1"
        assert session.client_id == "machine-02"
        assert len(session.sub_clients) == 1
        assert session.sub_clients[0].modalite is ModaliteType.AUDIO
        assert session.profil_id == "profil-admin"
        assert session.lieu_id == "bureau-02"
        assert session.timestamp_connexion == now
        assert session.timestamp_activite == now
        assert session.metadata == {"os": "linux"}

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        uid = uuid4()
        now = datetime.now(timezone.utc)

        sub = SubClientInfo(
            modalite=ModaliteType.AUDIO,
            direction=DirectionSubClient.SENDER,
            endpoint="ws://localhost:8000",
            statut=StatutSession.CONNECTE,
        )

        session = Session(
            id=uid,
            client_host="192.168.1.1",
            client_id="m1",
            sub_clients=[sub],
            profil_id="p1",
            lieu_id="l1",
            timestamp_connexion=now,
            timestamp_activite=now,
            metadata={"key": "val"},
        )

        json_str = session.model_dump_json()
        restaure = Session.model_validate_json(json_str)

        assert restaure.id == uid
        assert restaure.client_host == "192.168.1.1"
        assert restaure.client_id == "m1"
        assert len(restaure.sub_clients) == 1
        assert restaure.sub_clients[0].modalite is ModaliteType.AUDIO
        assert restaure.sub_clients[0].direction is DirectionSubClient.SENDER
        assert restaure.profil_id == "p1"
        assert restaure.lieu_id == "l1"
        assert restaure.timestamp_connexion == now
        assert restaure.timestamp_activite == now
        assert restaure.metadata == {"key": "val"}

    def test_id_unique_par_defaut(self):
        """Deux sessions sans id explicite ont des ids differents."""
        s1 = self._make_session()
        s2 = self._make_session()

        assert s1.id != s2.id

    def test_timestamps_utc(self):
        """Les timestamps par defaut sont en UTC."""
        session = self._make_session()

        assert session.timestamp_connexion.tzinfo is not None
        assert session.timestamp_connexion.tzinfo == timezone.utc
        assert session.timestamp_activite.tzinfo is not None
        assert session.timestamp_activite.tzinfo == timezone.utc

    def test_strip_whitespace(self):
        """Les espaces autour des chaines sont supprimes."""
        session = self._make_session(
            client_host="  192.168.1.1  ",
            client_id="  m1  ",
            profil_id="  p1  ",
            lieu_id="  l1  ",
        )

        assert session.client_host == "192.168.1.1"
        assert session.client_id == "m1"
        assert session.profil_id == "p1"
        assert session.lieu_id == "l1"

    def test_strict_rejette_string_pour_uuid(self):
        """strict=True empeche de passer une string pour l'UUID."""
        try:
            Session(
                id="12345678-1234-1234-1234-123456789abc",  # type: ignore[arg-type]
                client_host="192.168.1.1",
                client_id="m1",
                profil_id="p1",
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_sub_clients_multiples(self):
        """Plusieurs sous-clients sont supportes."""
        sub_audio = SubClientInfo(
            modalite=ModaliteType.AUDIO,
            direction=DirectionSubClient.SENDER,
            endpoint="ws://localhost:8000/audio",
            statut=StatutSession.CONNECTE,
        )
        sub_kb = SubClientInfo(
            modalite=ModaliteType.KEYBOARD,
            direction=DirectionSubClient.INTERPRETOR,
            endpoint="http://localhost:9000/kb",
            statut=StatutSession.CONNECTE,
        )

        session = self._make_session(sub_clients=[sub_audio, sub_kb])

        assert len(session.sub_clients) == 2
        assert session.sub_clients[0].modalite is ModaliteType.AUDIO
        assert session.sub_clients[1].modalite is ModaliteType.KEYBOARD
