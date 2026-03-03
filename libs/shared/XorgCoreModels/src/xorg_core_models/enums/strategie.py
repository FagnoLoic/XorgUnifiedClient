"""Enumeration des strategies de decision."""

from enum import StrEnum


class StrategieDecider(StrEnum):
    """Strategie d'orchestration des workers par un Decider."""

    SINGLE = "SINGLE"
    RACE = "RACE"
    CONSENSUS = "CONSENSUS"
    FALLBACK = "FALLBACK"
