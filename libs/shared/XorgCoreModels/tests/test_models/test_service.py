"""Tests pour le modele ServiceInfo."""

from datetime import datetime, timezone
from uuid import uuid4

from pydantic import ValidationError

from xorg_core_models.enums import (
    ModaliteType,
    SousTypeWorker,
    StatutService,
    TypeService,
)
from xorg_core_models.models.service import ServiceInfo


class TestServiceInfo:
    def _make_service(self, **overrides):
        """Helper pour creer un ServiceInfo avec des valeurs valides."""
        defaults = {
            "id": "stt-decider-01",
            "nom": "STT Decider",
            "type_service": TypeService.DECIDER,
            "endpoint": "http://localhost:8001",
            "statut": StatutService.UP,
            "version": "1.0.0",
        }
        defaults.update(overrides)
        return ServiceInfo(**defaults)

    def test_creation(self):
        """Creation avec les champs requis."""
        service = ServiceInfo(
            id="gateway-01",
            nom="Gateway API",
            type_service=TypeService.GATEWAY,
            endpoint="http://localhost:8000",
            statut=StatutService.UP,
            version="0.1.0",
        )

        assert service.id == "gateway-01"
        assert service.nom == "Gateway API"
        assert service.type_service is TypeService.GATEWAY
        assert service.endpoint == "http://localhost:8000"
        assert service.statut is StatutService.UP
        assert service.version == "0.1.0"

    def test_defaults(self):
        """Les valeurs par defaut sont correctes."""
        service = self._make_service()

        assert service.modalite is None
        assert service.capacites == {}
        assert service.sous_type_worker is None
        assert service.techno is None
        assert service.description is None
        assert isinstance(service.timestamp_enregistrement, datetime)
        assert isinstance(service.timestamp_heartbeat, datetime)

    def test_creation_complete(self):
        """Creation avec tous les champs remplis."""
        now = datetime.now(timezone.utc)

        service = ServiceInfo(
            id="stt-worker-01",
            nom="Whisper Worker",
            type_service=TypeService.WORKER,
            modalite=ModaliteType.AUDIO,
            endpoint="http://localhost:8010",
            statut=StatutService.UP,
            version="2.1.0",
            capacites={"modele": "whisper-large-v3", "langues": ["fr", "en"]},
            timestamp_enregistrement=now,
            timestamp_heartbeat=now,
        )

        assert service.modalite is ModaliteType.AUDIO
        assert service.capacites == {
            "modele": "whisper-large-v3",
            "langues": ["fr", "en"],
        }
        assert service.timestamp_enregistrement == now
        assert service.timestamp_heartbeat == now

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        now = datetime.now(timezone.utc)

        service = ServiceInfo(
            id="bus-input-01",
            nom="EventBus Input",
            type_service=TypeService.BUS,
            modalite=ModaliteType.AUDIO,
            endpoint="http://localhost:8020",
            statut=StatutService.DEGRADED,
            version="1.2.3",
            capacites={"max_queue": 1000},
            timestamp_enregistrement=now,
            timestamp_heartbeat=now,
        )

        json_str = service.model_dump_json()
        restaure = ServiceInfo.model_validate_json(json_str)

        assert restaure.id == "bus-input-01"
        assert restaure.nom == "EventBus Input"
        assert restaure.type_service is TypeService.BUS
        assert restaure.modalite is ModaliteType.AUDIO
        assert restaure.endpoint == "http://localhost:8020"
        assert restaure.statut is StatutService.DEGRADED
        assert restaure.version == "1.2.3"
        assert restaure.capacites == {"max_queue": 1000}
        assert restaure.timestamp_enregistrement == now
        assert restaure.timestamp_heartbeat == now

    def test_tous_les_types_service(self):
        """Chaque type de service est accepte."""
        for ts in TypeService:
            service = self._make_service(type_service=ts)
            assert service.type_service is ts

    def test_tous_les_statuts(self):
        """Chaque statut de service est accepte."""
        for statut in StatutService:
            service = self._make_service(statut=statut)
            assert service.statut is statut

    def test_modalite_optionnelle(self):
        """Un service peut ne pas avoir de modalite."""
        service = self._make_service(modalite=None)

        assert service.modalite is None

    def test_modalite_avec_valeur(self):
        """Un service peut avoir une modalite."""
        service = self._make_service(modalite=ModaliteType.KEYBOARD)

        assert service.modalite is ModaliteType.KEYBOARD

    def test_timestamps_utc(self):
        """Les timestamps par defaut sont en UTC."""
        service = self._make_service()

        assert service.timestamp_enregistrement.tzinfo is not None
        assert service.timestamp_enregistrement.tzinfo == timezone.utc
        assert service.timestamp_heartbeat.tzinfo is not None
        assert service.timestamp_heartbeat.tzinfo == timezone.utc

    def test_strip_whitespace(self):
        """Les espaces autour des chaines sont supprimes."""
        service = self._make_service(
            id="  svc-01  ",
            nom="  Mon Service  ",
            endpoint="  http://localhost:8000  ",
            version="  1.0.0  ",
        )

        assert service.id == "svc-01"
        assert service.nom == "Mon Service"
        assert service.endpoint == "http://localhost:8000"
        assert service.version == "1.0.0"

    def test_strict_rejette_string_pour_enum(self):
        """strict=True empeche de passer une string pour les enums."""
        try:
            ServiceInfo(
                id="s1",
                nom="Test",
                type_service="DECIDER",  # type: ignore[arg-type]
                endpoint="http://localhost",
                statut=StatutService.UP,
                version="1.0.0",
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_sous_type_worker(self):
        """Un Worker peut avoir un sous-type."""
        service = self._make_service(
            type_service=TypeService.WORKER,
            sous_type_worker=SousTypeWorker.CLASSIFICATEUR,
            techno="multilingual-e5",
            description="Matching semantique multilingue E5",
        )

        assert service.sous_type_worker is SousTypeWorker.CLASSIFICATEUR
        assert service.techno == "multilingual-e5"
        assert service.description == "Matching semantique multilingue E5"

    def test_sous_type_worker_serialisation(self):
        """Les nouveaux champs survivent a un aller-retour JSON."""
        service = self._make_service(
            type_service=TypeService.WORKER,
            sous_type_worker=SousTypeWorker.SEPARATEUR,
            techno="spacy",
            description="Decoupage de phrases",
        )

        json_str = service.model_dump_json()
        restaure = ServiceInfo.model_validate_json(json_str)

        assert restaure.sous_type_worker is SousTypeWorker.SEPARATEUR
        assert restaure.techno == "spacy"
        assert restaure.description == "Decoupage de phrases"

    def test_description_sans_sous_type(self):
        """Un service non-Worker peut avoir une description sans sous-type."""
        service = self._make_service(
            type_service=TypeService.GATEWAY,
            description="Reverse proxy et point d'entree unique",
        )

        assert service.sous_type_worker is None
        assert service.techno is None
        assert service.description == "Reverse proxy et point d'entree unique"

    def test_strict_rejette_string_pour_datetime(self):
        """strict=True empeche de passer une string pour les timestamps."""
        try:
            ServiceInfo(
                id="s1",
                nom="Test",
                type_service=TypeService.DECIDER,
                endpoint="http://localhost",
                statut=StatutService.UP,
                version="1.0.0",
                timestamp_enregistrement="2024-01-01T00:00:00Z",  # type: ignore[arg-type]
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass
