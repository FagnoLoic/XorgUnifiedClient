"""Tests pour les modeles WorkerRequest et WorkerResult."""

import base64
from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import ValidationError

from xorg_core_models.enums import ModaliteType
from xorg_core_models.models.worker import WorkerRequest, WorkerResult


class TestWorkerRequest:
    def _make_request(self, **overrides):
        """Helper pour creer un WorkerRequest avec des valeurs valides."""
        defaults = {
            "commande_input_id": uuid4(),
            "modalite": ModaliteType.AUDIO,
            "payload": b"audio-data-raw",
        }
        defaults.update(overrides)
        return WorkerRequest(**defaults)

    def test_creation(self):
        """Creation avec les champs requis."""
        cmd_id = uuid4()

        req = WorkerRequest(
            commande_input_id=cmd_id,
            modalite=ModaliteType.AUDIO,
            payload=b"audio-bytes",
        )

        assert isinstance(req.id, UUID)
        assert req.commande_input_id == cmd_id
        assert req.modalite is ModaliteType.AUDIO
        assert req.payload == b"audio-bytes"

    def test_defaults(self):
        """Les valeurs par defaut sont correctes."""
        req = self._make_request()

        assert isinstance(req.id, UUID)
        assert req.config == {}
        assert isinstance(req.timestamp, datetime)

    def test_creation_complete(self):
        """Creation avec tous les champs remplis."""
        uid = uuid4()
        cmd_id = uuid4()
        now = datetime.now(timezone.utc)

        req = WorkerRequest(
            id=uid,
            commande_input_id=cmd_id,
            modalite=ModaliteType.KEYBOARD,
            payload="texte brut",
            config={"modele": "whisper-large", "langue": "fr"},
            timestamp=now,
        )

        assert req.id == uid
        assert req.commande_input_id == cmd_id
        assert req.modalite is ModaliteType.KEYBOARD
        assert req.payload == "texte brut"
        assert req.config == {"modele": "whisper-large", "langue": "fr"}
        assert req.timestamp == now

    def test_payload_bytes(self):
        """Le payload accepte des bytes."""
        req = self._make_request(payload=b"\x00\x01\x02\xff")

        assert req.payload == b"\x00\x01\x02\xff"
        assert isinstance(req.payload, bytes)

    def test_payload_str(self):
        """Le payload accepte une string."""
        req = self._make_request(payload="commande textuelle")

        assert req.payload == "commande textuelle"
        assert isinstance(req.payload, str)

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees.

        Note : le champ payload est ``bytes | str``. En JSON, Pydantic
        serialise les bytes en base64 et les deserialise en bytes.
        Un payload str passe par JSON revient donc en bytes.
        """
        uid = uuid4()
        cmd_id = uuid4()
        now = datetime.now(timezone.utc)

        req = WorkerRequest(
            id=uid,
            commande_input_id=cmd_id,
            modalite=ModaliteType.AUDIO,
            payload=b"audio-raw-data",
            config={"k": "v"},
            timestamp=now,
        )

        json_str = req.model_dump_json()
        restaure = WorkerRequest.model_validate_json(json_str)

        assert restaure.id == uid
        assert restaure.commande_input_id == cmd_id
        assert restaure.modalite is ModaliteType.AUDIO
        assert restaure.payload == b"audio-raw-data"
        assert restaure.config == {"k": "v"}
        assert restaure.timestamp == now

    def test_id_unique_par_defaut(self):
        """Deux requetes sans id explicite ont des ids differents."""
        r1 = self._make_request()
        r2 = self._make_request()

        assert r1.id != r2.id

    def test_timestamp_utc(self):
        """Le timestamp par defaut est en UTC."""
        req = self._make_request()

        assert req.timestamp.tzinfo is not None
        assert req.timestamp.tzinfo == timezone.utc

    def test_strict_rejette_string_pour_uuid(self):
        """strict=True empeche de passer une string pour les UUIDs."""
        try:
            WorkerRequest(
                commande_input_id="12345678-1234-1234-1234-123456789abc",  # type: ignore[arg-type]
                modalite=ModaliteType.AUDIO,
                payload=b"data",
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_strict_rejette_string_pour_enum(self):
        """strict=True empeche de passer une string pour modalite."""
        try:
            WorkerRequest(
                commande_input_id=uuid4(),
                modalite="AUDIO",  # type: ignore[arg-type]
                payload=b"data",
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass


class TestWorkerResult:
    def _make_result(self, **overrides):
        """Helper pour creer un WorkerResult avec des valeurs valides."""
        defaults = {
            "request_id": uuid4(),
            "worker_id": "stt-whisper-01",
            "succes": True,
            "contenu": "texte transcrit",
            "confiance": 0.92,
            "duree_ms": 1500,
        }
        defaults.update(overrides)
        return WorkerResult(**defaults)

    def test_creation(self):
        """Creation avec les champs requis."""
        req_id = uuid4()

        result = WorkerResult(
            request_id=req_id,
            worker_id="stt-01",
            succes=True,
            duree_ms=500,
        )

        assert isinstance(result.id, UUID)
        assert result.request_id == req_id
        assert result.worker_id == "stt-01"
        assert result.succes is True
        assert result.duree_ms == 500

    def test_defaults(self):
        """Les valeurs par defaut sont correctes."""
        result = WorkerResult(
            request_id=uuid4(),
            worker_id="w1",
            succes=True,
            duree_ms=100,
        )

        assert isinstance(result.id, UUID)
        assert result.contenu is None
        assert result.confiance == 0.0
        assert result.erreur is None
        assert result.metadata == {}

    def test_creation_complete(self):
        """Creation avec tous les champs remplis."""
        uid = uuid4()
        req_id = uuid4()

        result = WorkerResult(
            id=uid,
            request_id=req_id,
            worker_id="stt-whisper-large",
            succes=True,
            contenu="Texte reconnu",
            confiance=0.98,
            duree_ms=2000,
            erreur=None,
            metadata={"modele": "whisper-large-v3"},
        )

        assert result.id == uid
        assert result.request_id == req_id
        assert result.worker_id == "stt-whisper-large"
        assert result.succes is True
        assert result.contenu == "Texte reconnu"
        assert result.confiance == 0.98
        assert result.duree_ms == 2000
        assert result.erreur is None
        assert result.metadata == {"modele": "whisper-large-v3"}

    def test_resultat_echec(self):
        """Un resultat en echec avec erreur."""
        result = self._make_result(
            succes=False,
            contenu=None,
            confiance=0.0,
            erreur="Timeout du modele",
        )

        assert result.succes is False
        assert result.contenu is None
        assert result.confiance == 0.0
        assert result.erreur == "Timeout du modele"

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        uid = uuid4()
        req_id = uuid4()

        result = WorkerResult(
            id=uid,
            request_id=req_id,
            worker_id="tts-coqui-01",
            succes=True,
            contenu="audio genere",
            confiance=0.85,
            duree_ms=3000,
            erreur=None,
            metadata={"voix": "fr-female"},
        )

        json_str = result.model_dump_json()
        restaure = WorkerResult.model_validate_json(json_str)

        assert restaure.id == uid
        assert restaure.request_id == req_id
        assert restaure.worker_id == "tts-coqui-01"
        assert restaure.succes is True
        assert restaure.contenu == "audio genere"
        assert restaure.confiance == 0.85
        assert restaure.duree_ms == 3000
        assert restaure.erreur is None
        assert restaure.metadata == {"voix": "fr-female"}

    def test_confiance_borne_inferieure(self):
        """confiance doit etre >= 0."""
        try:
            self._make_result(confiance=-0.1)
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_confiance_borne_superieure(self):
        """confiance doit etre <= 1."""
        try:
            self._make_result(confiance=1.1)
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_confiance_bornes_exactes(self):
        """confiance accepte 0.0 et 1.0."""
        r_min = self._make_result(confiance=0.0)
        r_max = self._make_result(confiance=1.0)

        assert r_min.confiance == 0.0
        assert r_max.confiance == 1.0

    def test_id_unique_par_defaut(self):
        """Deux resultats sans id explicite ont des ids differents."""
        r1 = self._make_result()
        r2 = self._make_result()

        assert r1.id != r2.id

    def test_strip_whitespace(self):
        """Les espaces autour des chaines sont supprimes."""
        result = self._make_result(
            worker_id="  w1  ",
            contenu="  texte  ",
            erreur="  erreur  ",
        )

        assert result.worker_id == "w1"
        assert result.contenu == "texte"
        assert result.erreur == "erreur"

    def test_strict_rejette_string_pour_uuid(self):
        """strict=True empeche de passer une string pour les UUIDs."""
        try:
            WorkerResult(
                request_id="12345678-1234-1234-1234-123456789abc",  # type: ignore[arg-type]
                worker_id="w1",
                succes=True,
                duree_ms=100,
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_strict_rejette_int_pour_bool(self):
        """strict=True empeche de passer 1/0 pour succes."""
        try:
            WorkerResult(
                request_id=uuid4(),
                worker_id="w1",
                succes=1,  # type: ignore[arg-type]
                duree_ms=100,
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_strict_rejette_float_pour_int(self):
        """strict=True empeche de passer un float pour duree_ms."""
        try:
            WorkerResult(
                request_id=uuid4(),
                worker_id="w1",
                succes=True,
                duree_ms=100.0,  # type: ignore[arg-type]
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_payload_brut_none_par_defaut(self):
        """payload_brut est None par defaut."""
        result = self._make_result()
        assert result.payload_brut is None

    def test_payload_brut_bytes(self):
        """payload_brut accepte des bytes bruts."""
        wav = b"\x00\x01\x02\xff" * 100
        result = self._make_result(payload_brut=wav)
        assert result.payload_brut == wav
        assert isinstance(result.payload_brut, bytes)

    def test_payload_brut_base64_string(self):
        """payload_brut accepte une string base64 et la decode en bytes."""
        original = b"audio-wav-data"
        b64 = base64.b64encode(original).decode("ascii")
        result = self._make_result(payload_brut=b64)
        assert result.payload_brut == original
        assert isinstance(result.payload_brut, bytes)

    def test_payload_brut_serialisation_json(self):
        """payload_brut survit a un aller-retour JSON (bytes -> base64 -> bytes)."""
        wav = b"fake-wav-header-RIFF\x00\x01\x02"
        result = self._make_result(payload_brut=wav)

        json_str = result.model_dump_json()
        restaure = WorkerResult.model_validate_json(json_str)

        assert restaure.payload_brut == wav
        assert isinstance(restaure.payload_brut, bytes)

    def test_payload_brut_none_serialisation_json(self):
        """payload_brut=None survit a la serialisation JSON."""
        result = self._make_result(payload_brut=None)

        json_str = result.model_dump_json()
        restaure = WorkerResult.model_validate_json(json_str)

        assert restaure.payload_brut is None

    def test_payload_brut_model_dump(self):
        """payload_brut est encode en base64 dans model_dump(mode='json')."""
        wav = b"audio-data"
        result = self._make_result(payload_brut=wav)

        dump = result.model_dump(mode="json")
        assert dump["payload_brut"] == base64.b64encode(wav).decode("ascii")
