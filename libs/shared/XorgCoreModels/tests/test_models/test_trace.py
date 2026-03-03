"""Tests du modele TraceCommande."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from xorg_core_models.enums import StatutTrace
from xorg_core_models.models.trace import TraceCommande


class TestTraceCommande:
    def test_creation_minimale(self):
        cmd_id = uuid4()
        session_id = uuid4()
        trace = TraceCommande(
            commande_input_id=cmd_id,
            session_id=session_id,
            statut=StatutTrace.EN_COURS,
        )
        assert isinstance(trace.id, UUID)
        assert trace.commande_input_id == cmd_id
        assert trace.commande_output_ids == []
        assert trace.session_id == session_id
        assert isinstance(trace.timestamp_reception, datetime)
        assert trace.timestamp_fin is None
        assert trace.noeuds_traverses == []
        assert trace.statut is StatutTrace.EN_COURS
        assert trace.duree_ms is None
        assert trace.metadata == {}

    def test_creation_complete(self):
        cmd_id = uuid4()
        session_id = uuid4()
        output_id_1 = uuid4()
        output_id_2 = uuid4()
        ts_reception = datetime.now(timezone.utc)
        ts_fin = datetime.now(timezone.utc)
        trace = TraceCommande(
            commande_input_id=cmd_id,
            commande_output_ids=[output_id_1, output_id_2],
            session_id=session_id,
            timestamp_reception=ts_reception,
            timestamp_fin=ts_fin,
            noeuds_traverses=["noeud_1", "noeud_2", "noeud_3"],
            statut=StatutTrace.TERMINE,
            duree_ms=150,
            metadata={"source": "test", "tentatives": 1},
        )
        assert trace.commande_output_ids == [output_id_1, output_id_2]
        assert trace.timestamp_reception == ts_reception
        assert trace.timestamp_fin == ts_fin
        assert trace.noeuds_traverses == ["noeud_1", "noeud_2", "noeud_3"]
        assert trace.statut is StatutTrace.TERMINE
        assert trace.duree_ms == 150
        assert trace.metadata == {"source": "test", "tentatives": 1}

    def test_statut_erreur(self):
        trace = TraceCommande(
            commande_input_id=uuid4(),
            session_id=uuid4(),
            statut=StatutTrace.ERREUR,
            metadata={"erreur": "timeout"},
        )
        assert trace.statut is StatutTrace.ERREUR
        assert trace.metadata["erreur"] == "timeout"

    def test_timestamp_reception_est_utc_par_defaut(self):
        trace = TraceCommande(
            commande_input_id=uuid4(),
            session_id=uuid4(),
            statut=StatutTrace.EN_COURS,
        )
        assert trace.timestamp_reception.tzinfo is not None

    def test_serialisation_json_aller_retour(self):
        trace = TraceCommande(
            commande_input_id=uuid4(),
            commande_output_ids=[uuid4()],
            session_id=uuid4(),
            noeuds_traverses=["n1", "n2"],
            statut=StatutTrace.TERMINE,
            duree_ms=42,
            metadata={"version": 1},
        )
        json_str = trace.model_dump_json()
        restaure = TraceCommande.model_validate_json(json_str)
        assert restaure == trace
        assert restaure.statut is StatutTrace.TERMINE
        assert restaure.duree_ms == 42

    def test_serialisation_preserve_liste_output_ids(self):
        ids = [uuid4(), uuid4(), uuid4()]
        trace = TraceCommande(
            commande_input_id=uuid4(),
            commande_output_ids=ids,
            session_id=uuid4(),
            statut=StatutTrace.EN_COURS,
        )
        json_str = trace.model_dump_json()
        restaure = TraceCommande.model_validate_json(json_str)
        assert restaure.commande_output_ids == ids

    def test_strict_rejette_string_pour_uuid(self):
        with pytest.raises(ValidationError):
            TraceCommande(
                commande_input_id="pas-un-uuid",
                session_id=uuid4(),
                statut=StatutTrace.EN_COURS,
            )

    def test_strict_rejette_string_pour_enum(self):
        with pytest.raises(ValidationError):
            TraceCommande(
                commande_input_id=uuid4(),
                session_id=uuid4(),
                statut="EN_COURS",
            )

    def test_strict_rejette_float_pour_duree_ms(self):
        with pytest.raises(ValidationError):
            TraceCommande(
                commande_input_id=uuid4(),
                session_id=uuid4(),
                statut=StatutTrace.EN_COURS,
                duree_ms=150.5,
            )

    def test_strict_rejette_bool_pour_duree_ms(self):
        """strict=True : bool n'est pas accepte pour int."""
        with pytest.raises(ValidationError):
            TraceCommande(
                commande_input_id=uuid4(),
                session_id=uuid4(),
                statut=StatutTrace.EN_COURS,
                duree_ms=True,
            )

    def test_noeuds_traverses_strip_whitespace(self):
        trace = TraceCommande(
            commande_input_id=uuid4(),
            session_id=uuid4(),
            statut=StatutTrace.EN_COURS,
            noeuds_traverses=["  n1  ", "n2  "],
        )
        assert trace.noeuds_traverses == ["n1", "n2"]

    def test_tous_les_statuts(self):
        """Verifie que tous les statuts de l'enum sont acceptes."""
        for statut in StatutTrace:
            trace = TraceCommande(
                commande_input_id=uuid4(),
                session_id=uuid4(),
                statut=statut,
            )
            assert trace.statut is statut
