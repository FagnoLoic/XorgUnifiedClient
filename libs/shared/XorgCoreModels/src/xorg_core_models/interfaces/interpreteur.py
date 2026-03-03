"""Interface abstraite pour le moteur d'interpretation."""

from abc import ABC, abstractmethod

from xorg_core_models.models.commande_input import CommandeInput
from xorg_core_models.models.commande_output import CommandeOutput


class IInterpreteur(ABC):
    """Contrat du moteur d'interpretation (InterpretorAPI)."""

    @abstractmethod
    async def interpreter(
        self, commande: CommandeInput
    ) -> list[CommandeOutput]:
        """Interprete une commande et produit N sorties."""
