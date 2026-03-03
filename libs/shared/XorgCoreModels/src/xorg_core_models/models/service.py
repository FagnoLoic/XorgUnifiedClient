"""Modele d'information sur un service."""

from datetime import datetime, timezone
from pydantic import Field

from xorg_core_models._base import ModeleBase
from xorg_core_models.enums import (
    ModaliteType,
    SousTypeWorker,
    StatutService,
    TypeService,
)


class ServiceInfo(ModeleBase):
    """Information d'enregistrement d'un service dans le registry."""

    id: str
    nom: str
    type_service: TypeService
    modalite: ModaliteType | None = None
    endpoint: str
    statut: StatutService
    version: str
    capacites: dict = {}
    sous_type_worker: SousTypeWorker | None = None
    techno: str | None = None
    description: str | None = None
    timestamp_enregistrement: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    timestamp_heartbeat: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
