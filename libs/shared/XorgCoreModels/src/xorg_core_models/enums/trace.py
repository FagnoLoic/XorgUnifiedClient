"""Enumeration des statuts de trace."""

from enum import StrEnum


class StatutTrace(StrEnum):
    """Statut d'execution d'une trace de commande."""

    EN_COURS = "EN_COURS"
    TERMINE = "TERMINE"
    ERREUR = "ERREUR"
