"""Modeles de profil utilisateur et de lieu."""

from xorg_core_models._base import ModeleBase
from xorg_core_models.enums import ModaliteType


class Profil(ModeleBase):
    """Profil de configuration utilisateur."""

    id: str
    nom: str
    modalites_actives: list[ModaliteType]
    config_deciders: dict = {}
    config_interpretor: dict = {}
    metadata: dict = {}


class Lieu(ModeleBase):
    """Lieu physique ou se trouvent des clients."""

    id: str
    nom: str
    profil_defaut: str
    contraintes: dict = {}
    metadata: dict = {}
