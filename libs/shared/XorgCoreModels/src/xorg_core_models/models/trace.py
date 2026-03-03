"""Modele de trace d'execution d'une commande."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import Field

from xorg_core_models._base import ModeleBase
from xorg_core_models.enums import StatutTrace


class TraceCommande(ModeleBase):
    """Trace complete du parcours d'une commande dans le systeme."""

    id: UUID = Field(default_factory=uuid4)
    commande_input_id: UUID
    commande_output_ids: list[UUID] = []
    session_id: UUID
    timestamp_reception: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    timestamp_fin: datetime | None = None
    noeuds_traverses: list[str] = []
    statut: StatutTrace
    duree_ms: int | None = None
    metadata: dict = {}
