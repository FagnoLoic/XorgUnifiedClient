"""Modeles de requete et resultat pour les workers."""

import base64
from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import Field, field_serializer, field_validator

from xorg_core_models._base import ModeleBase
from xorg_core_models.enums import ModaliteType


class WorkerRequest(ModeleBase):
    """Requete envoyee a un worker pour traitement."""

    id: UUID = Field(default_factory=uuid4)
    commande_input_id: UUID
    modalite: ModaliteType
    payload: bytes | str
    config: dict = {}
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class WorkerResult(ModeleBase):
    """Resultat retourne par un worker apres traitement."""

    id: UUID = Field(default_factory=uuid4)
    request_id: UUID
    worker_id: str
    succes: bool
    contenu: str | None = None
    confiance: float = Field(default=0.0, ge=0.0, le=1.0)
    duree_ms: int
    erreur: str | None = None
    metadata: dict = {}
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
