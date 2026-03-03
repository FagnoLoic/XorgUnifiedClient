"""Interface abstraite pour les workers."""

from abc import ABC, abstractmethod
from collections.abc import AsyncIterator

from xorg_core_models.models.service import ServiceInfo
from xorg_core_models.models.worker import WorkerRequest, WorkerResult


class IWorker(ABC):
    """Contrat pour chaque worker du systeme (Whisper, Coqui, etc.)."""

    @abstractmethod
    async def info(self) -> ServiceInfo:
        """Retourne les informations du worker pour le ServiceRegistry."""

    @abstractmethod
    async def traiter(self, request: WorkerRequest) -> WorkerResult:
        """Traite une requete unitaire."""

    @abstractmethod
    async def traiter_stream(
        self, request: WorkerRequest
    ) -> AsyncIterator[WorkerResult]:
        """Traite une requete en streaming (audio progressif)."""
        yield  # type: ignore[misc]

    @abstractmethod
    async def health(self) -> bool:
        """Verifie la sante du worker."""
