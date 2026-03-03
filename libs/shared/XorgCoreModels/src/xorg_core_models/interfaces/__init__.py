"""Interfaces abstraites (ABCs) du systeme XorgAssiste."""

from xorg_core_models.interfaces.decider import IDecider
from xorg_core_models.interfaces.interpreteur import IInterpreteur
from xorg_core_models.interfaces.registre_arbres import IRegistreInstances
from xorg_core_models.interfaces.registre_services import IRegistreServices
from xorg_core_models.interfaces.worker import IWorker

__all__ = [
    "IDecider",
    "IInterpreteur",
    "IRegistreInstances",
    "IRegistreServices",
    "IWorker",
]
