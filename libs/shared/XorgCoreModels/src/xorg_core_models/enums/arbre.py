"""Enumerations liees aux instances de machines a etats."""

from enum import StrEnum


class EtatInstance(StrEnum):
    """Statut d'une instance de machine a etats."""

    RUN = "RUN"
    BROUILLON = "BROUILLON"


class TypeMemoire(StrEnum):
    """Type de memoire SLM."""

    LONGUE = "LONGUE"
    COURTE = "COURTE"
    TRAVAIL = "TRAVAIL"
