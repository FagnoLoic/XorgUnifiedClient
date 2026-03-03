"""Enumerations liees aux services du systeme."""

from enum import StrEnum


class StatutService(StrEnum):
    """Statut de sante d'un service."""

    UP = "UP"
    DOWN = "DOWN"
    DEGRADED = "DEGRADED"


class TypeService(StrEnum):
    """Type de service dans l'architecture."""

    DECIDER = "DECIDER"
    WORKER = "WORKER"
    BUS = "BUS"
    GATEWAY = "GATEWAY"
    INTERPRETOR = "INTERPRETOR"
    CLIENT = "CLIENT"
    CLASSIFIER = "CLASSIFIER"
    AUTH = "AUTH"
