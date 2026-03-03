"""Enumerations de classification et de priorite des commandes."""

from enum import StrEnum


class Classification(StrEnum):
    """Classification du type de traitement d'une commande."""

    FSM = "FSM"
    SLM = "SLM"
    BRUIT = "BRUIT"
    NON_COMPRIS = "NON_COMPRIS"


class Priorite(StrEnum):
    """Niveau de priorite d'une commande."""

    HAUTE = "HAUTE"
    NORMALE = "NORMALE"
    BASSE = "BASSE"
