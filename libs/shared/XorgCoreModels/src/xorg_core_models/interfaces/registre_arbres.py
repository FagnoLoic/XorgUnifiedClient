"""Interface abstraite pour le registre des instances de machines."""

from abc import ABC, abstractmethod
from uuid import UUID

from xorg_core_models.models.fsm import Instance, MachineAEtat


class IRegistreInstances(ABC):
    """Contrat pour la persistence des instances de machines."""

    @abstractmethod
    async def charger_instances_run(self, user_id: str) -> list[Instance]:
        """Charge toutes les instances RUN d'un user."""

    @abstractmethod
    async def charger_instances_brouillon(self) -> list[Instance]:
        """Charge toutes les instances BROUILLON (store)."""

    @abstractmethod
    async def copier_vers_run(self, instance_id: UUID, user_id: str) -> Instance:
        """Copie une instance brouillon vers RUN pour un user."""

    @abstractmethod
    async def supprimer_instance(self, instance_id: UUID) -> None:
        """Supprime une instance."""

    @abstractmethod
    async def charger_machines(self, instance_id: UUID) -> list[MachineAEtat]:
        """Charge les machines d'une instance."""
