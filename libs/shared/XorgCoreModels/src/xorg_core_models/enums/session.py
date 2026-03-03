"""Enumeration des statuts de session."""

from enum import StrEnum


class StatutSession(StrEnum):
    """Statut de connexion d'une session client."""

    CONNECTE = "CONNECTE"
    DECONNECTE = "DECONNECTE"
    INACTIF = "INACTIF"
