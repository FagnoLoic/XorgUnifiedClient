"""Modele de commande d'entree (immutable)."""

import base64
from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import ConfigDict, Field, field_serializer, field_validator

from xorg_core_models._base import ModeleBase
from xorg_core_models.enums import (
    Classification,
    ModaliteType,
    Priorite,
    SourceOrigine,
)


class ContexteCommande(ModeleBase):
    """Contexte associe a une commande d'entree."""

    profil_id: str
    lieu_id: str
    etat_machine: str | None = None
    metadata: dict = {}


class CommandeInput(ModeleBase):
    """Commande d'entree normalisee, immutable apres creation.

    Represente une commande captee par un client et normalisee
    par le pipeline d'entree.
    """

    model_config = ConfigDict(frozen=True)

    id: UUID = Field(default_factory=uuid4)
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    user_id: str | None = None
    source_id: str
    source_type: SourceOrigine
    modalite: ModaliteType
    classification: Classification | None = None
    confiance: float | None = Field(default=None, ge=0.0, le=1.0)
    match: float | None = Field(default=None, ge=0.0, le=1.0)
    contenu: str
    intention: str | None = None
    commande_input_design_id: str | None = None
    session_id: UUID
    contexte: ContexteCommande
    priorite: Priorite
    trace: list[str] = []
    payload_brut: bytes | None = None
    nb_decoupages: int | None = None
    decoupages: list[str] | None = None
    decoupages_reconnus: list[int] | None = None

    @field_validator("payload_brut", mode="before")
    @classmethod
    def _decoder_payload(cls, v):
        """Accepte bytes bruts ou string base64 (depuis JSON)."""
        if v is None or isinstance(v, bytes):
            return v
        if isinstance(v, str):
            return base64.b64decode(v)
        return v

    @field_serializer("payload_brut")
    @classmethod
    def _serialiser_payload(cls, v: bytes | None, _info) -> str | None:
        """Encode payload_brut en base64 pour la serialisation JSON."""
        if v is None:
            return None
        return base64.b64encode(v).decode("ascii")
