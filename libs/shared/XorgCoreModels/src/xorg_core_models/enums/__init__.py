"""Enumerations partagees du systeme XorgAssiste."""

from xorg_core_models.enums.arbre import EtatInstance, TypeMemoire
from xorg_core_models.enums.ciblage import ModeCiblage
from xorg_core_models.enums.classification import Classification, Priorite
from xorg_core_models.enums.service import StatutService, TypeService
from xorg_core_models.enums.session import StatutSession
from xorg_core_models.enums.source import ModaliteType, SourceOrigine
from xorg_core_models.enums.sous_type_worker import SousTypeWorker
from xorg_core_models.enums.strategie import StrategieDecider
from xorg_core_models.enums.trace import StatutTrace

__all__ = [
    "Classification",
    "EtatInstance",
    "ModaliteType",
    "ModeCiblage",
    "Priorite",
    "SousTypeWorker",
    "SourceOrigine",
    "StatutService",
    "StatutSession",
    "StatutTrace",
    "StrategieDecider",
    "TypeMemoire",
    "TypeService",
]
