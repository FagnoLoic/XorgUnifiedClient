"""Enumeration des sous-types de Workers."""

from enum import StrEnum


class SousTypeWorker(StrEnum):
    """Sous-type fonctionnel d'un Worker."""

    SEPARATEUR = "SEPARATEUR"
    CLASSIFICATEUR = "CLASSIFICATEUR"
    TRANSCODEUR = "TRANSCODEUR"
