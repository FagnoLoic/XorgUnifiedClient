"""Enumerations liees a l'origine et la modalite des commandes."""

from enum import StrEnum


class SourceOrigine(StrEnum):
    """Origine d'une commande dans le systeme."""

    CLIENT = "CLIENT"
    INTERNAL = "INTERNAL"


class ModaliteType(StrEnum):
    """Type de modalite d'interaction."""

    AUDIO = "AUDIO"
    KEYBOARD = "KEYBOARD"
