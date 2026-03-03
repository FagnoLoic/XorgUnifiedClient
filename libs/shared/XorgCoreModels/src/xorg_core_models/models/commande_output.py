"""Modele de commande de sortie."""

import base64
from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import Field, field_serializer, field_validator

from xorg_core_models._base import ModeleBase
from xorg_core_models.enums import Classification, ModaliteType, Priorite


class Destination(ModeleBase):
    """Destinataire d'une commande de sortie."""

    client_id: str
    modalite: ModaliteType
    endpoint: str | None = None


class CommandeOutput(ModeleBase):
    """Commande de sortie generee par le moteur d'interpretation."""

    id: UUID = Field(default_factory=uuid4)
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    user_id: str | None = None
    commande_input_id: UUID
    session_id: UUID
    modalite_cible: ModaliteType
    classification: Classification
    intention: str | None = None
    contenu: str
    parametres: dict = {}
    metadata: dict = {}
    destinations: list[Destination] = []
    priorite: Priorite
    persona_id: UUID | None = None
    instance_id: UUID | None = None
    trace: list[str] = []
    payload_brut: bytes | None = None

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
