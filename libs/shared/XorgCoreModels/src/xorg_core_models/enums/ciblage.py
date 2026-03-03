"""Enumeration des modes de ciblage pour le routage des sorties."""

from enum import StrEnum


class ModeCiblage(StrEnum):
    """Mode de ciblage des destinataires d'une commande de sortie."""

    MEME_HOST = "MEME_HOST"
    LISTE = "LISTE"
    PLAGE_IP = "PLAGE_IP"
    LIEU = "LIEU"
    BROADCAST = "BROADCAST"
