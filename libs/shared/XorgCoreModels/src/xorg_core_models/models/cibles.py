"""Modele de ciblage des destinataires."""

from xorg_core_models._base import ModeleBase
from xorg_core_models.enums import ModaliteType, ModeCiblage


class Cibles(ModeleBase):
    """Definition du ciblage pour le routage des commandes de sortie."""

    mode: ModeCiblage
    clients_ids: list[str] | None = None
    plages_ip: list[str] | None = None
    lieu_id: str | None = None
    modalites_cibles: list[ModaliteType] | None = None
    exclure: list[str] | None = None
