"""Fixtures partagees pour les tests XorgCoreModels."""

from uuid import uuid4

import pytest

from xorg_core_models.enums import (
    Classification,
    EtatInstance,
    ModaliteType,
    ModeCiblage,
    Priorite,
    SourceOrigine,
    StatutSession,
    TypeMemoire,
)
from xorg_core_models.models.cibles import Cibles
from xorg_core_models.models.commande_input import CommandeInput, ContexteCommande
from xorg_core_models.models.commande_output import CommandeOutput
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
from xorg_core_models.models.session import DirectionSubClient, SubClientInfo


@pytest.fixture
def instance_brouillon():
    """Instance BROUILLON (store) pour les tests."""
    return Instance(etat=EtatInstance.BROUILLON)


@pytest.fixture
def instance_run():
    """Instance RUN pour les tests."""
    return Instance(user_id="user-1", etat=EtatInstance.RUN)


@pytest.fixture
def modalite_audio():
    """Modalite AUDIO pour les tests."""
    return Modalite(id=1, nom="AUDIO")


@pytest.fixture
def modalite_keyboard():
    """Modalite KEYBOARD pour les tests."""
    return Modalite(id=2, nom="KEYBOARD")


@pytest.fixture
def etat_idle(instance_brouillon):
    """Etat idle pour les tests."""
    return Etat(
        id="idle",
        instance_id=instance_brouillon.id,
        machine_id="machine-1",
        nom="Idle",
    )


@pytest.fixture
def etat_actif(instance_brouillon):
    """Etat actif pour les tests."""
    return Etat(
        id="actif",
        instance_id=instance_brouillon.id,
        machine_id="machine-1",
        nom="Actif",
    )


@pytest.fixture
def transition(instance_brouillon):
    """Transition minimale pour les tests."""
    return Transition(
        id="t-1",
        instance_id=instance_brouillon.id,
        machine_id="machine-1",
        etat_source_id="idle",
        etat_cible_id="actif",
    )


@pytest.fixture
def variable(instance_brouillon):
    """Variable minimale pour les tests."""
    return Variable(
        id="var-1",
        instance_id=instance_brouillon.id,
        machine_id="machine-1",
        nom="volume",
        type="number",
        valeur_defaut="50",
    )


@pytest.fixture
def machine_a_etat(instance_brouillon):
    """MachineAEtat minimale pour les tests."""
    return MachineAEtat(
        id="machine-1",
        instance_id=instance_brouillon.id,
        nom="Machine Test",
        etat_initial_id="idle",
    )


@pytest.fixture
def commande_input_design(instance_brouillon):
    """CommandeInputDesign minimale pour les tests."""
    return CommandeInputDesign(
        id="ci-1",
        instance_id=instance_brouillon.id,
        modalite_id=1,
        classification=Classification.FSM,
        intention="allumer",
        confiance_min=0.8,
        match_min=0.7,
    )


@pytest.fixture
def commande_output_design(instance_brouillon):
    """CommandeOutputDesign minimale pour les tests."""
    return CommandeOutputDesign(
        id="co-1",
        instance_id=instance_brouillon.id,
        modalite_cible_id=1,
        classification=Classification.FSM,
        intention="confirmer",
    )


@pytest.fixture
def slm_persona():
    """SLMPersona minimale pour les tests."""
    return SLMPersona(
        nom="Assistant",
        contenu="Tu es un assistant vocal francophone.",
    )


@pytest.fixture
def contexte_commande():
    """Contexte de commande minimal pour les tests."""
    return ContexteCommande(profil_id="profil-1", lieu_id="lieu-1")


@pytest.fixture
def commande_input(contexte_commande):
    """CommandeInput minimale pour les tests."""
    return CommandeInput(
        source_id="client-1",
        source_type=SourceOrigine.CLIENT,
        modalite=ModaliteType.AUDIO,
        classification=Classification.FSM,
        confiance=0.95,
        contenu="test",
        session_id=uuid4(),
        contexte=contexte_commande,
        priorite=Priorite.NORMALE,
    )


@pytest.fixture
def cibles_meme_host():
    """Cibles en mode MEME_HOST pour les tests."""
    return Cibles(mode=ModeCiblage.MEME_HOST)


@pytest.fixture
def sub_client_info():
    """SubClientInfo minimal pour les tests."""
    return SubClientInfo(
        modalite=ModaliteType.AUDIO,
        direction=DirectionSubClient.SENDER,
        endpoint="ws://localhost:8001/audio",
        statut=StatutSession.CONNECTE,
    )
