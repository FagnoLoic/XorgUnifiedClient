"""Modele de base partage pour tous les modeles du systeme."""

from pydantic import BaseModel, ConfigDict


class ModeleBase(BaseModel):
    """Classe de base pour tous les modeles Pydantic du systeme.

    Configuration partagee :
    - Validation stricte des types
    - Suppression des espaces en debut/fin de chaine
    - Validation des valeurs par defaut
    """

    model_config = ConfigDict(
        strict=True,
        str_strip_whitespace=True,
        validate_default=True,
    )
