# XorgCoreModels

Bibliotheque partagee contenant tous les modeles, interfaces et contrats du systeme.

## Responsabilite

- 12 enumerations StrEnum (source, classification, arbre, service, strategie, session, ciblage, trace)
- 16 modeles Pydantic v2 (commandes, session, noeuds, FSM, workers, services, profils, traces)
- 5 interfaces abstraites async (IWorker, IDecider, IInterpreteur, IRegistreServices, IRegistreArbres)
- Union discriminee NoeudDecision (5 variantes)
- Machine a etats hierarchique (EtatFSM, self-referentiel)

## Dependances

Aucune dependance vers les autres projets. Tous les autres projets dependent de celui-ci.

## Installation

```bash
cd shared/XorgCoreModels
uv sync
```

## Tests

```bash
uv run pytest -v
```

## Utilisation

```python
from xorg_core_models import CommandeInput, NoeudDecision, IWorker
```

## Documentation

Voir [doc/README.md](doc/README.md) pour le catalogue complet.

## Statut

Implemente - Iteration 0 (Fondations)
