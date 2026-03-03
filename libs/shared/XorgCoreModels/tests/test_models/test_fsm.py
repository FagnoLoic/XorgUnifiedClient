"""Tests pour les modeles FSM : Instance, Modalite, MachineAEtat, Etat, Variable,
Transition, CommandeInputDesign, CommandeOutputDesign, TransitionCommandeInput,
TransitionCommandeOutput, SLMPersona, SLMContext."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import ValidationError

from xorg_core_models.enums import Classification, EtatInstance, TypeMemoire
from xorg_core_models.models.fsm import (
    CommandeInputDesign,
    CommandeOutputDesign,
    Etat,
    Instance,
    MachineAEtat,
    Modalite,
    SLMContext,
    SLMPersona,
    Transition,
    TransitionCommandeInput,
    TransitionCommandeOutput,
    Variable,
)


# ---------------------------------------------------------------------------
# Instance
# ---------------------------------------------------------------------------


class TestInstance:
    def test_creation_brouillon_par_defaut(self):
        inst = Instance()
        assert isinstance(inst.id, UUID)
        assert inst.user_id is None
        assert inst.etat is EtatInstance.BROUILLON
        assert isinstance(inst.date_creation, datetime)

    def test_creation_run(self):
        inst = Instance(user_id="user-42", etat=EtatInstance.RUN)
        assert inst.user_id == "user-42"
        assert inst.etat is EtatInstance.RUN

    def test_serialisation_json(self):
        inst = Instance(user_id="u1", etat=EtatInstance.RUN)
        json_str = inst.model_dump_json()
        restaure = Instance.model_validate_json(json_str)
        assert restaure.id == inst.id
        assert restaure.user_id == "u1"
        assert restaure.etat is EtatInstance.RUN

    def test_id_unique(self):
        i1 = Instance()
        i2 = Instance()
        assert i1.id != i2.id


# ---------------------------------------------------------------------------
# Modalite
# ---------------------------------------------------------------------------


class TestModalite:
    def test_creation(self):
        mod = Modalite(id=1, nom="AUDIO")
        assert mod.id == 1
        assert mod.nom == "AUDIO"

    def test_serialisation_json(self):
        mod = Modalite(id=2, nom="KEYBOARD")
        json_str = mod.model_dump_json()
        restaure = Modalite.model_validate_json(json_str)
        assert restaure == mod

    def test_strip_whitespace(self):
        mod = Modalite(id=1, nom="  AUDIO  ")
        assert mod.nom == "AUDIO"


# ---------------------------------------------------------------------------
# MachineAEtat
# ---------------------------------------------------------------------------


class TestMachineAEtat:
    def test_creation_minimale(self):
        iid = uuid4()
        m = MachineAEtat(id="m1", instance_id=iid, nom="Television")
        assert m.id == "m1"
        assert m.instance_id == iid
        assert m.nom == "Television"
        assert m.description is None
        assert m.etat_initial_id is None
        assert m.etat_courant_id is None
        assert m.parent_etat_id is None

    def test_creation_complete(self):
        iid = uuid4()
        m = MachineAEtat(
            id="m1",
            instance_id=iid,
            nom="Television",
            description="Gestion de la television",
            etat_initial_id="eteint",
            etat_courant_id="allume",
            parent_etat_id="parent-etat",
        )
        assert m.description == "Gestion de la television"
        assert m.etat_initial_id == "eteint"
        assert m.etat_courant_id == "allume"
        assert m.parent_etat_id == "parent-etat"

    def test_serialisation_json(self):
        iid = uuid4()
        m = MachineAEtat(
            id="m1", instance_id=iid, nom="Test",
            etat_initial_id="idle", etat_courant_id="idle",
        )
        json_str = m.model_dump_json()
        restaure = MachineAEtat.model_validate_json(json_str)
        assert restaure == m

    def test_strip_whitespace(self):
        iid = uuid4()
        m = MachineAEtat(id="  m1  ", instance_id=iid, nom="  Test  ")
        assert m.id == "m1"
        assert m.nom == "Test"


# ---------------------------------------------------------------------------
# Etat
# ---------------------------------------------------------------------------


class TestEtat:
    def test_creation(self):
        iid = uuid4()
        e = Etat(id="e1", instance_id=iid, machine_id="m1", nom="Idle")
        assert e.id == "e1"
        assert e.instance_id == iid
        assert e.machine_id == "m1"
        assert e.nom == "Idle"

    def test_serialisation_json(self):
        iid = uuid4()
        e = Etat(id="e1", instance_id=iid, machine_id="m1", nom="Actif")
        json_str = e.model_dump_json()
        restaure = Etat.model_validate_json(json_str)
        assert restaure == e

    def test_strip_whitespace(self):
        iid = uuid4()
        e = Etat(id="  e1  ", instance_id=iid, machine_id="  m1  ", nom="  Idle  ")
        assert e.id == "e1"
        assert e.machine_id == "m1"
        assert e.nom == "Idle"


# ---------------------------------------------------------------------------
# Variable
# ---------------------------------------------------------------------------


class TestVariable:
    def test_creation_minimale(self):
        iid = uuid4()
        v = Variable(id="v1", instance_id=iid, machine_id="m1", nom="volume", type="number")
        assert v.id == "v1"
        assert v.nom == "volume"
        assert v.type == "number"
        assert v.valeur_defaut is None
        assert v.valeur is None

    def test_creation_complete(self):
        iid = uuid4()
        v = Variable(
            id="v1", instance_id=iid, machine_id="m1",
            nom="volume", type="number",
            valeur_defaut="50", valeur="75",
        )
        assert v.valeur_defaut == "50"
        assert v.valeur == "75"

    def test_serialisation_json(self):
        iid = uuid4()
        v = Variable(
            id="v1", instance_id=iid, machine_id="m1",
            nom="mode", type="string", valeur_defaut="normal",
        )
        json_str = v.model_dump_json()
        restaure = Variable.model_validate_json(json_str)
        assert restaure == v

    def test_strip_whitespace(self):
        iid = uuid4()
        v = Variable(
            id="v1", instance_id=iid, machine_id="m1",
            nom="  volume  ", type="  number  ",
            valeur_defaut="  50  ",
        )
        assert v.nom == "volume"
        assert v.type == "number"
        assert v.valeur_defaut == "50"


# ---------------------------------------------------------------------------
# Transition
# ---------------------------------------------------------------------------


class TestTransition:
    def test_creation_minimale(self):
        iid = uuid4()
        t = Transition(
            id="t1", instance_id=iid, machine_id="m1",
            etat_source_id="idle", etat_cible_id="actif",
        )
        assert t.id == "t1"
        assert t.etat_source_id == "idle"
        assert t.etat_cible_id == "actif"
        assert t.nom is None
        assert t.priorite == 0

    def test_creation_complete(self):
        iid = uuid4()
        t = Transition(
            id="t1", instance_id=iid, machine_id="m1",
            nom="allumer",
            etat_source_id="eteint", etat_cible_id="allume",
            priorite=10,
        )
        assert t.nom == "allumer"
        assert t.priorite == 10

    def test_serialisation_json(self):
        iid = uuid4()
        t = Transition(
            id="t1", instance_id=iid, machine_id="m1",
            nom="demarrer",
            etat_source_id="s1", etat_cible_id="s2",
            priorite=5,
        )
        json_str = t.model_dump_json()
        restaure = Transition.model_validate_json(json_str)
        assert restaure == t

    def test_strip_whitespace(self):
        iid = uuid4()
        t = Transition(
            id="  t1  ", instance_id=iid, machine_id="m1",
            etat_source_id="  idle  ", etat_cible_id="  actif  ",
        )
        assert t.id == "t1"
        assert t.etat_source_id == "idle"
        assert t.etat_cible_id == "actif"

    def test_strict_rejette_float_pour_priorite(self):
        iid = uuid4()
        try:
            Transition(
                id="t1", instance_id=iid, machine_id="m1",
                etat_source_id="a", etat_cible_id="b",
                priorite=1.0,  # type: ignore[arg-type]
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass


# ---------------------------------------------------------------------------
# CommandeInputDesign
# ---------------------------------------------------------------------------


class TestCommandeInputDesign:
    def test_creation_minimale(self):
        iid = uuid4()
        ci = CommandeInputDesign(
            id="ci-1", instance_id=iid, modalite_id=1,
            classification=Classification.FSM,
        )
        assert ci.id == "ci-1"
        assert ci.modalite_id == 1
        assert ci.classification is Classification.FSM
        assert ci.intention is None
        assert ci.confiance_min is None
        assert ci.match_min is None
        assert ci.metadata == {}

    def test_creation_complete(self):
        iid = uuid4()
        ci = CommandeInputDesign(
            id="ci-1", instance_id=iid, modalite_id=1,
            classification=Classification.FSM,
            intention="allumer",
            confiance_min=0.8, match_min=0.7,
            metadata={"source": "test"},
        )
        assert ci.intention == "allumer"
        assert ci.confiance_min == 0.8
        assert ci.match_min == 0.7
        assert ci.metadata == {"source": "test"}

    def test_classification_slm(self):
        iid = uuid4()
        ci = CommandeInputDesign(
            id="ci-2", instance_id=iid, modalite_id=1,
            classification=Classification.SLM,
        )
        assert ci.classification is Classification.SLM

    def test_serialisation_json(self):
        iid = uuid4()
        ci = CommandeInputDesign(
            id="ci-1", instance_id=iid, modalite_id=1,
            classification=Classification.FSM,
            intention="test", confiance_min=0.9,
        )
        json_str = ci.model_dump_json()
        restaure = CommandeInputDesign.model_validate_json(json_str)
        assert restaure == ci


# ---------------------------------------------------------------------------
# CommandeOutputDesign
# ---------------------------------------------------------------------------


class TestCommandeOutputDesign:
    def test_creation_minimale(self):
        iid = uuid4()
        co = CommandeOutputDesign(
            id="co-1", instance_id=iid, modalite_cible_id=1,
            classification=Classification.FSM,
        )
        assert co.id == "co-1"
        assert co.modalite_cible_id == 1
        assert co.classification is Classification.FSM
        assert co.intention is None
        assert co.metadata is None
        assert co.parametres is None
        assert co.persona_id is None
        assert co.priorite is None

    def test_creation_complete(self):
        iid = uuid4()
        persona = uuid4()
        co = CommandeOutputDesign(
            id="co-1", instance_id=iid, modalite_cible_id=2,
            classification=Classification.SLM,
            intention="repondre",
            metadata={"voix": "fr"},
            parametres={"vitesse": 1.0},
            persona_id=persona,
            priorite="HAUTE",
        )
        assert co.intention == "repondre"
        assert co.metadata == {"voix": "fr"}
        assert co.parametres == {"vitesse": 1.0}
        assert co.persona_id == persona
        assert co.priorite == "HAUTE"

    def test_null_signifie_copier_depuis_input(self):
        """Les champs None dans CommandeOutputDesign = copier depuis input au runtime."""
        iid = uuid4()
        co = CommandeOutputDesign(
            id="co-1", instance_id=iid, modalite_cible_id=1,
            classification=Classification.FSM,
        )
        assert co.intention is None
        assert co.metadata is None
        assert co.parametres is None

    def test_serialisation_json(self):
        iid = uuid4()
        co = CommandeOutputDesign(
            id="co-1", instance_id=iid, modalite_cible_id=1,
            classification=Classification.FSM,
            intention="confirmer",
        )
        json_str = co.model_dump_json()
        restaure = CommandeOutputDesign.model_validate_json(json_str)
        assert restaure == co


# ---------------------------------------------------------------------------
# TransitionCommandeInput
# ---------------------------------------------------------------------------


class TestTransitionCommandeInput:
    def test_creation(self):
        iid = uuid4()
        tci = TransitionCommandeInput(
            transition_id="t1", commande_input_id="ci-1", instance_id=iid,
        )
        assert tci.transition_id == "t1"
        assert tci.commande_input_id == "ci-1"
        assert tci.instance_id == iid

    def test_serialisation_json(self):
        iid = uuid4()
        tci = TransitionCommandeInput(
            transition_id="t1", commande_input_id="ci-1", instance_id=iid,
        )
        json_str = tci.model_dump_json()
        restaure = TransitionCommandeInput.model_validate_json(json_str)
        assert restaure == tci


# ---------------------------------------------------------------------------
# TransitionCommandeOutput
# ---------------------------------------------------------------------------


class TestTransitionCommandeOutput:
    def test_creation_avec_ordre_defaut(self):
        iid = uuid4()
        tco = TransitionCommandeOutput(
            transition_id="t1", commande_output_id="co-1", instance_id=iid,
        )
        assert tco.ordre == 0

    def test_creation_avec_ordre(self):
        iid = uuid4()
        tco = TransitionCommandeOutput(
            transition_id="t1", commande_output_id="co-1", instance_id=iid, ordre=2,
        )
        assert tco.ordre == 2

    def test_serialisation_json(self):
        iid = uuid4()
        tco = TransitionCommandeOutput(
            transition_id="t1", commande_output_id="co-1", instance_id=iid, ordre=1,
        )
        json_str = tco.model_dump_json()
        restaure = TransitionCommandeOutput.model_validate_json(json_str)
        assert restaure == tco


# ---------------------------------------------------------------------------
# SLMPersona
# ---------------------------------------------------------------------------


class TestSLMPersona:
    def test_creation_minimale(self):
        p = SLMPersona(nom="Assistant", contenu="Tu es un assistant.")
        assert isinstance(p.id, UUID)
        assert p.nom == "Assistant"
        assert p.contenu == "Tu es un assistant."
        assert p.user_id is None
        assert isinstance(p.date_creation, datetime)

    def test_creation_avec_user(self):
        p = SLMPersona(nom="Perso", contenu="Persona custom.", user_id="user-1")
        assert p.user_id == "user-1"

    def test_serialisation_json(self):
        p = SLMPersona(nom="Test", contenu="Contenu test")
        json_str = p.model_dump_json()
        restaure = SLMPersona.model_validate_json(json_str)
        assert restaure.id == p.id
        assert restaure.nom == "Test"

    def test_id_unique(self):
        p1 = SLMPersona(nom="A", contenu="a")
        p2 = SLMPersona(nom="B", contenu="b")
        assert p1.id != p2.id


# ---------------------------------------------------------------------------
# SLMContext
# ---------------------------------------------------------------------------


class TestSLMContext:
    def test_creation(self):
        pid = uuid4()
        ctx = SLMContext(
            user_id="user-1", persona_id=pid,
            sujet="meteo", type_memoire=TypeMemoire.COURTE,
        )
        assert isinstance(ctx.id, UUID)
        assert ctx.user_id == "user-1"
        assert ctx.persona_id == pid
        assert ctx.sujet == "meteo"
        assert ctx.type_memoire is TypeMemoire.COURTE
        assert ctx.messages == []
        assert isinstance(ctx.date_creation, datetime)
        assert isinstance(ctx.date_maj, datetime)

    def test_creation_avec_messages(self):
        pid = uuid4()
        msgs = [{"role": "user", "content": "Bonjour"}, {"role": "assistant", "content": "Salut!"}]
        ctx = SLMContext(
            user_id="user-1", persona_id=pid,
            sujet="discussion", type_memoire=TypeMemoire.LONGUE,
            messages=msgs,
        )
        assert len(ctx.messages) == 2
        assert ctx.messages[0]["role"] == "user"

    def test_types_memoire(self):
        pid = uuid4()
        for tm in TypeMemoire:
            ctx = SLMContext(
                user_id="u", persona_id=pid,
                sujet="s", type_memoire=tm,
            )
            assert ctx.type_memoire is tm

    def test_serialisation_json(self):
        pid = uuid4()
        ctx = SLMContext(
            user_id="user-1", persona_id=pid,
            sujet="test", type_memoire=TypeMemoire.TRAVAIL,
            messages=[{"role": "system", "content": "ok"}],
        )
        json_str = ctx.model_dump_json()
        restaure = SLMContext.model_validate_json(json_str)
        assert restaure.id == ctx.id
        assert restaure.type_memoire is TypeMemoire.TRAVAIL
        assert len(restaure.messages) == 1
