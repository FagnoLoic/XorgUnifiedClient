"""Interface abstraite pour le registre de services."""

from abc import ABC, abstractmethod

from xorg_core_models.enums import ModaliteType, StatutService, TypeService
from xorg_core_models.models.service import ServiceInfo


class IRegistreServices(ABC):
    """Contrat du ServiceRegistry."""

    @abstractmethod
    async def enregistrer(self, service: ServiceInfo) -> None:
        """Enregistre un nouveau service."""

    @abstractmethod
    async def desinscrire(self, service_id: str) -> None:
        """Desinscrit un service du registre."""

    @abstractmethod
    async def decouvrir(
        self,
        type: TypeService,
        modalite: ModaliteType | None = None,
    ) -> list[ServiceInfo]:
        """Decouvre les services par type et modalite optionnelle."""

    @abstractmethod
    async def heartbeat(self, service_id: str) -> None:
        """Met a jour le timestamp de heartbeat d'un service."""

    @abstractmethod
    async def health(self, service_id: str) -> StatutService:
        """Retourne le statut de sante d'un service."""
