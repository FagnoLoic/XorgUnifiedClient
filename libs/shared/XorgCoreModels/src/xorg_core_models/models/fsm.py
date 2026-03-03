"""Modeles miroir BDD pour les machines a etats, instances et SLM."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import Field

from xorg_core_models._base import ModeleBase
from xorg_core_models.enums import Classification, EtatInstance, ModaliteType, TypeMemoire


# ---------------------------------------------------------------------------
# Instance
# ---------------------------------------------------------------------------


class Instance(ModeleBase):
    """Instance = copie d'une machine pour un user (RUN ou BROUILLON)."""

    id: UUID = Field(default_factory=uuid4)
    user_id: str | None = None
    etat: EtatInstance = EtatInstance.BROUILLON
    date_creation: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# ---------------------------------------------------------------------------
# Modalite
# ---------------------------------------------------------------------------


class Modalite(ModeleBase):
    """Modalite d'interaction (table referentiel)."""

    id: int
    nom: str


# ---------------------------------------------------------------------------
# Design — Machine a etat, Etat, Variable, Transition
# ---------------------------------------------------------------------------


class MachineAEtat(ModeleBase):
    """Machine a etats finis (design + runtime)."""

    id: str
    instance_id: UUID
    nom: str
    description: str | None = None
    etat_initial_id: str | None = None
    etat_courant_id: str | None = None
    parent_etat_id: str | None = None
    couleur: str | None = None
    icone: str | None = None


class Etat(ModeleBase):
    """Etat d'une machine a etats."""

    id: str
    instance_id: UUID
    machine_id: str
    nom: str


class Variable(ModeleBase):
    """Variable d'une machine a etats (design + runtime)."""

    id: str
    instance_id: UUID
    machine_id: str
    nom: str
    type: str
    valeur_defaut: str | None = None
    valeur: str | None = None


class Transition(ModeleBase):
    """Transition entre deux etats."""

    id: str
    instance_id: UUID
    machine_id: str
    nom: str | None = None
    etat_source_id: str
    etat_cible_id: str
    priorite: int = 0


# ---------------------------------------------------------------------------
# Commandes design (templates dans les transitions)
# ---------------------------------------------------------------------------


class CommandeInputDesign(ModeleBase):
    """CommandeInput attendue (template en BDD, pas une commande runtime)."""

    id: str
    instance_id: UUID
    modalite_id: int
    classification: Classification
    intention: str | None = None
    confiance_min: float | None = None
    match_min: float | None = None
    metadata: dict = {}


class CommandeOutputDesign(ModeleBase):
    """CommandeOutput generee (template en BDD). Champs null = copier depuis input."""

    id: str
    instance_id: UUID
    modalite_cible_id: int
    classification: Classification
    intention: str | None = None
    metadata: dict | None = None
    parametres: dict | None = None
    persona_id: UUID | None = None
    priorite: str | None = None


# ---------------------------------------------------------------------------
# Tables de jointure
# ---------------------------------------------------------------------------


class TransitionCommandeInput(ModeleBase):
    """Lien transition <-> commande_input attendue."""

    transition_id: str
    commande_input_id: str
    instance_id: UUID


class TransitionCommandeOutput(ModeleBase):
    """Lien transition <-> commande_output generee (avec ordre)."""

    transition_id: str
    commande_output_id: str
    instance_id: UUID
    ordre: int = 0


# ---------------------------------------------------------------------------
# SLM
# ---------------------------------------------------------------------------


class SLMPersona(ModeleBase):
    """Persona SLM (system prompt pour le DeciderOutputToLLM)."""

    id: UUID = Field(default_factory=uuid4)
    nom: str
    contenu: str
    user_id: str | None = None
    date_creation: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SLMContext(ModeleBase):
    """Contexte de conversation SLM (memoire par user + persona + sujet)."""

    id: UUID = Field(default_factory=uuid4)
    user_id: str
    persona_id: UUID
    sujet: str
    type_memoire: TypeMemoire
    messages: list[dict] = []
    date_creation: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    date_maj: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
