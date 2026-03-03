"""Modele d'administrateur."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import Field

from xorg_core_models._base import ModeleBase


class Admin(ModeleBase):
    """Administrateur du systeme."""

    id: UUID = Field(default_factory=uuid4)
    login: str
    actif: bool = True
    date_creation: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
