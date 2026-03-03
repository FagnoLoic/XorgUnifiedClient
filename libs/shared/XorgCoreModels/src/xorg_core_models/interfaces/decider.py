"""Interface abstraite pour les deciders."""

from abc import ABC, abstractmethod

from xorg_core_models.enums import StrategieDecider
from xorg_core_models.models.commande_input import CommandeInput
from xorg_core_models.models.commande_output import CommandeOutput
from xorg_core_models.models.service import ServiceInfo
from xorg_core_models.models.worker import WorkerResult


class IDecider(ABC):
    """Contrat pour chaque decider du systeme (STT, TTS, etc.)."""

    @abstractmethod
    async def traiter(
        self, commande: CommandeInput | CommandeOutput
    ) -> WorkerResult:
        """Orchestre les workers selon la strategie configuree."""

    @abstractmethod
    async def strategie(self) -> StrategieDecider:
        """Retourne la strategie d'orchestration courante."""

    @abstractmethod
    async def workers_disponibles(self) -> list[ServiceInfo]:
        """Interroge le registry pour lister les workers disponibles."""

    @abstractmethod
    async def configurer(
        self, strategie: StrategieDecider, config: dict
    ) -> None:
        """Change la strategie d'orchestration a chaud."""
