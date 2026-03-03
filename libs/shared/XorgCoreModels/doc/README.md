# Documentation XorgCoreModels

Bibliotheque fondation du monorepo XorgAssiteProject.
Tous les 16 autres sous-projets en dependent.

## Catalogue des enumerations

| Enum | Module | Valeurs |
|------|--------|---------|
| `SourceOrigine` | `enums.source` | CLIENT, INTERNAL |
| `ModaliteType` | `enums.source` | AUDIO, KEYBOARD |
| `Classification` | `enums.classification` | FSM, SLM, BRUIT |
| `Priorite` | `enums.classification` | HAUTE, NORMALE, BASSE |
| `StatutArbre` | `enums.arbre` | BROUILLON, ACTIF, INACTIF, ARCHIVE |
| `TypeNoeud` | `enums.arbre` | CONDITION, ACTION, FSM, ROUTEUR, REFERENCE |
| `StatutService` | `enums.service` | UP, DOWN, DEGRADED |
| `TypeService` | `enums.service` | DECIDER, WORKER, BUS, GATEWAY, INTERPRETOR |
| `StrategieDecider` | `enums.strategie` | SINGLE, RACE, CONSENSUS, FALLBACK |
| `StatutSession` | `enums.session` | CONNECTE, DECONNECTE, INACTIF |
| `ModeCiblage` | `enums.ciblage` | MEME_HOST, LISTE, PLAGE_IP, LIEU, BROADCAST |
| `StatutTrace` | `enums.trace` | EN_COURS, TERMINE, ERREUR |

Toutes les enums sont des `StrEnum` (Python 3.12 natif) pour une serialisation JSON native.

## Catalogue des modeles

### Modele de base

`ModeleBase` (`_base.py`) — Classe parente de tous les modeles.
- `strict=True` : validation stricte des types
- `str_strip_whitespace=True` : nettoyage automatique des chaines
- `validate_default=True` : validation des valeurs par defaut

### Modeles simples

| Modele | Module | Champs principaux |
|--------|--------|-------------------|
| `Cibles` | `models.cibles` | mode, clients_ids?, plages_ip?, lieu_id?, modalites_cibles?, exclure? |
| `Profil` | `models.profil` | id, nom, modalites_actives, config_deciders, config_interpretor, metadata |
| `Lieu` | `models.profil` | id, nom, profil_defaut, contraintes, metadata |
| `Admin` | `models.admin` | id (UUID), login, actif, date_creation |
| `Transition` | `models.fsm` | etat_source, etat_cible, declencheur, garde?, actions, priorite |
| `EtatFSM` | `models.fsm` | id, nom, sous_etats? (self-ref), transitions, actions_entree, actions_sortie, timeout_ms? |

### Modeles composites

| Modele | Module | Champs principaux |
|--------|--------|-------------------|
| `ContexteCommande` | `models.commande_input` | profil_id, lieu_id, etat_fsm?, metadata |
| `CommandeInput` | `models.commande_input` | id, timestamp, source_id, source_type, modalite, classification, confiance [0-1], contenu, intention?, session_id, contexte, priorite, trace (frozen=True) |
| `Destination` | `models.commande_output` | client_id, modalite, endpoint? |
| `CommandeOutput` | `models.commande_output` | id, timestamp, commande_input_id, session_id, modalite_cible, type_action, contenu, parametres, destinations, priorite, arbre_source_id?, trace |
| `SubClientInfo` | `models.session` | modalite, direction, endpoint, statut |
| `Session` | `models.session` | id, client_host, client_id, sub_clients, profil_id, lieu_id?, timestamps, metadata |
| `WorkerRequest` | `models.worker` | id, commande_input_id, modalite, payload (bytes\|str), config, timestamp |
| `WorkerResult` | `models.worker` | id, request_id, worker_id, succes, contenu?, confiance [0-1], duree_ms, erreur?, metadata |
| `ServiceInfo` | `models.service` | id, nom, type_service, modalite?, endpoint, statut, version, capacites, timestamps |

### Modeles complexes

| Modele | Module | Champs principaux |
|--------|--------|-------------------|
| `NoeudCondition` | `models.noeud` | id, type="CONDITION", expression, si_vrai, si_faux, on_erreur?, metadata |
| `NoeudAction` | `models.noeud` | id, type="ACTION", modalite_cible, type_action, parametres, cibles, suivant?, on_erreur?, metadata |
| `NoeudFSM` | `models.noeud` | id, type="FSM", etats, etat_initial, transitions, suivant?, on_erreur?, metadata |
| `NoeudRouteur` | `models.noeud` | id, type="ROUTEUR", branches (dict[str,UUID]), on_erreur?, metadata |
| `NoeudReference` | `models.noeud` | id, type="REFERENCE", arbre_cible_id, on_erreur?, metadata |
| `NoeudDecision` | `models.noeud` | Union discriminee des 5 variantes ci-dessus (discriminator="type") |
| `Declencheur` | `models.noeud` | source?, modalite?, pattern, contexte_filtre?, priorite |
| `NoeudPublie` | `models.noeud_publie` | id, noeud (NoeudDecision), actif, priorite, exclusif, declencheurs, versions, date_publication |
| `TraceCommande` | `models.trace` | id, commande_input_id, commande_output_ids, session_id, timestamps, noeuds_traverses, statut, duree_ms?, metadata |

## Interfaces abstraites (ABCs async)

### IWorker (`interfaces.worker`)
```python
async def info() -> ServiceInfo
async def traiter(request: WorkerRequest) -> WorkerResult
async def traiter_stream(request: WorkerRequest) -> AsyncIterator[WorkerResult]
async def health() -> bool
```

### IDecider (`interfaces.decider`)
```python
async def traiter(commande: CommandeInput | CommandeOutput) -> WorkerResult
async def strategie() -> StrategieDecider
async def workers_disponibles() -> list[ServiceInfo]
async def configurer(strategie: StrategieDecider, config: dict) -> None
```

### IInterpreteur (`interfaces.interpreteur`)
```python
async def interpreter(commande: CommandeInput) -> list[CommandeOutput]
async def charger_noeuds(noeuds: list[NoeudPublie]) -> None
async def valider(noeud: NoeudPublie) -> list[str]
```

### IRegistreServices (`interfaces.registre_services`)
```python
async def enregistrer(service: ServiceInfo) -> None
async def desinscrire(service_id: str) -> None
async def decouvrir(type: TypeService, modalite: ModaliteType | None) -> list[ServiceInfo]
async def heartbeat(service_id: str) -> None
async def health(service_id: str) -> StatutService
```

### IRegistreArbres (`interfaces.registre_arbres`)
```python
async def charger_actifs() -> list[NoeudPublie]
async def sauvegarder(noeud: NoeudPublie) -> None
async def publier(noeud_id: UUID) -> None
async def depublier(noeud_id: UUID) -> None
async def supprimer(noeud_id: UUID) -> None
async def historique(noeud_id: UUID) -> list[NoeudPublie]
async def chercher(filtre: dict) -> list[NoeudPublie]
```

## Diagramme de dependances

```
enums (aucune dependance)
  |
  v
_base.py (pydantic.BaseModel)
  |
  v
models simples : cibles, profil, admin, fsm
  |
  v
models composites : commande_input, commande_output, session, worker, service
  |
  v
models complexes : noeud (-> cibles, fsm), noeud_publie (-> noeud), trace
  |
  v
interfaces (-> models)
```

## Exemples d'utilisation

```python
from xorg_core_models import (
    CommandeInput, ContexteCommande, NoeudDecision, NoeudCondition,
    SourceOrigine, ModaliteType, Classification, Priorite,
)
from uuid import uuid4

# Creer une commande d'entree
cmd = CommandeInput(
    source_id="client-bureau-01",
    source_type=SourceOrigine.CLIENT,
    modalite=ModaliteType.AUDIO,
    classification=Classification.FSM,
    confiance=0.95,
    contenu="allume la lumiere du salon",
    session_id=uuid4(),
    contexte=ContexteCommande(profil_id="loic", lieu_id="maison"),
    priorite=Priorite.NORMALE,
)

# Serialiser en JSON
json_str = cmd.model_dump_json()

# Deserialiser
cmd2 = CommandeInput.model_validate_json(json_str)
assert cmd2.contenu == "allume la lumiere du salon"

# Union discriminee
noeud = NoeudCondition(
    expression="confiance > 0.8",
    si_vrai=uuid4(),
    si_faux=uuid4(),
)
assert noeud.type == "CONDITION"
```
