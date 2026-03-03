"""Modeles de session client."""

from datetime import datetime, timezone
from enum import StrEnum
from uuid import UUID, uuid4

from pydantic import Field

from xorg_core_models._base import ModeleBase
from xorg_core_models.enums import ModaliteType, StatutSession


class DirectionSubClient(StrEnum):
    """Direction du flux d'un sous-client dans une session."""

    SENDER = "SENDER"
    INTERPRETOR = "INTERPRETOR"


class SubClientInfo(ModeleBase):
    """Information sur un sous-client au sein d'une session."""

    modalite: ModaliteType
    direction: DirectionSubClient
    endpoint: str
    statut: StatutSession


class Session(ModeleBase):
    """Session de connexion d'un client au systeme."""

    id: UUID = Field(default_factory=uuid4)
    client_host: str
    client_id: str
    sub_clients: list[SubClientInfo] = []
    profil_id: str
    lieu_id: str | None = None
    timestamp_connexion: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    timestamp_activite: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    metadata: dict = {}
