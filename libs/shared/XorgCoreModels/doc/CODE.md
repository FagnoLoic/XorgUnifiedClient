# XorgCoreModels -- Documentation detaillee du code source

> Version : 0.1.0 | Python 3.12 | Dependance unique : Pydantic v2 (>=2.10, <3)

## Table des matieres

1. [Vue d'ensemble](#1-vue-densemble)
2. [Arborescence du projet](#2-arborescence-du-projet)
3. [Build system et dependances](#3-build-system-et-dependances)
4. [Point d'entree public -- `__init__.py`](#4-point-dentree-public----__init__py)
5. [Classe de base -- `_base.py`](#5-classe-de-base----_basepy)
6. [Enumerations -- `enums/`](#6-enumerations----enums)
7. [Modeles de donnees -- `models/`](#7-modeles-de-donnees----models)
8. [Interfaces abstraites -- `interfaces/`](#8-interfaces-abstraites----interfaces)
9. [Patterns techniques cles](#9-patterns-techniques-cles)
10. [Role dans l'architecture globale](#10-role-dans-larchitecture-globale)
11. [Conventions et regles de contribution](#11-conventions-et-regles-de-contribution)

---

## 1. Vue d'ensemble

XorgCoreModels est la **bibliotheque fondation** du systeme XorgAssiste. Elle definit l'ensemble des structures de donnees (enumerations, modeles Pydantic, interfaces abstraites) partagees par tous les sous-projets du monorepo (17+ services).

Cette bibliotheque n'a **aucune dependance externe** hormis Pydantic v2. Elle ne contient ni logique metier, ni acces base de donnees, ni appel reseau. Son role est strictement de fournir un **vocabulaire commun type-safe** a tout l'ecosysteme.

Chiffres cles :

- 12 enumerations `StrEnum`
- 16 modeles Pydantic v2
- 5 interfaces abstraites asynchrones (ABC)
- 244 tests (pytest, ~0.43s)

---

## 2. Arborescence du projet

```
shared/XorgCoreModels/
├── pyproject.toml                          # Build system (hatchling) + deps
├── doc/
│   ├── README.md
│   └── CODE.md                             # Ce fichier
├── tests/                                  # 244 tests pytest
└── src/xorg_core_models/                   # Code source
    ├── __init__.py                         # API publique (__all__)
    ├── _base.py                            # ModeleBase (BaseModel strict)
    │
    ├── enums/                              # 12 enumerations StrEnum
    │   ├── __init__.py                     # Re-export centralise
    │   ├── arbre.py                        # StatutArbre, TypeNoeud
    │   ├── ciblage.py                      # ModeCiblage
    │   ├── classification.py               # Classification, Priorite
    │   ├── service.py                      # StatutService, TypeService
    │   ├── session.py                      # StatutSession
    │   ├── source.py                       # SourceOrigine, ModaliteType
    │   ├── strategie.py                    # StrategieDecider
    │   └── trace.py                        # StatutTrace
    │
    ├── models/                             # 16 modeles Pydantic
    │   ├── __init__.py                     # Re-export centralise
    │   ├── admin.py                        # Admin
    │   ├── cibles.py                       # Cibles
    │   ├── commande_input.py               # CommandeInput (frozen), ContexteCommande
    │   ├── commande_output.py              # CommandeOutput, Destination
    │   ├── fsm.py                          # EtatFSM (auto-referentiel), Transition
    │   ├── noeud.py                        # 5 variantes + NoeudDecision + Declencheur
    │   ├── noeud_publie.py                 # NoeudPublie
    │   ├── profil.py                       # Profil, Lieu
    │   ├── service.py                      # ServiceInfo
    │   ├── session.py                      # Session, SubClientInfo, DirectionSubClient
    │   ├── trace.py                        # TraceCommande
    │   └── worker.py                       # WorkerRequest, WorkerResult
    │
    └── interfaces/                         # 5 ABC asynchrones
        ├── __init__.py                     # Re-export centralise
        ├── decider.py                      # IDecider
        ├── interpreteur.py                 # IInterpreteur
        ├── registre_arbres.py              # IRegistreArbres
        ├── registre_services.py            # IRegistreServices
        └── worker.py                       # IWorker
```

---

## 3. Build system et dependances

Fichier `pyproject.toml` :

```toml
[project]
name = "xorg-core-models"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = ["pydantic>=2.10,<3"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/xorg_core_models"]
```

- **Build backend** : Hatchling (PEP 517). Le layout `src/` est explicitement declare.
- **Dependance runtime unique** : Pydantic v2 (>=2.10, <3).
- **Dependances dev** : pytest (>=8.0) et pytest-asyncio (>=0.25), dans un `dependency-group` distinct.
- **Installation locale** : les autres sous-projets referencent XorgCoreModels comme source locale dans leur `pyproject.toml`, puis `uv sync` installe la bibliotheque en mode editable.
- **Tests** : `pytest` avec `asyncio_mode = "auto"` (pas besoin de marquer `@pytest.mark.asyncio` individuellement).

---

## 4. Point d'entree public -- `__init__.py`

Le fichier racine `src/xorg_core_models/__init__.py` constitue l'**API publique unique** de la bibliotheque. Il importe et re-exporte toutes les classes et enumerations via `__all__`, organise en trois blocs :

1. **12 Enumerations** : `Classification`, `ModaliteType`, `ModeCiblage`, `Priorite`, `SourceOrigine`, `StatutArbre`, `StatutService`, `StatutSession`, `StatutTrace`, `StrategieDecider`, `TypeNoeud`, `TypeService`
2. **16+ Modeles** : `Admin`, `Cibles`, `CommandeInput`, `CommandeOutput`, `ContexteCommande`, `Declencheur`, `Destination`, `DirectionSubClient`, `EtatFSM`, `Lieu`, `NoeudAction`, `NoeudCondition`, `NoeudDecision`, `NoeudFSM`, `NoeudPublie`, `NoeudReference`, `NoeudRouteur`, `Profil`, `ServiceInfo`, `Session`, `SubClientInfo`, `TraceCommande`, `Transition`, `WorkerRequest`, `WorkerResult`
3. **5 Interfaces** : `IDecider`, `IInterpreteur`, `IRegistreArbres`, `IRegistreServices`, `IWorker`

Tout import consommateur se fait depuis la racine :

```python
from xorg_core_models import CommandeInput, ModaliteType, IWorker
```

Le `__all__` explicite garantit que seuls les symboles publics sont exposes, meme avec `from xorg_core_models import *`.

---

## 5. Classe de base -- `_base.py`

```python
class ModeleBase(BaseModel):
    model_config = ConfigDict(
        strict=True,
        str_strip_whitespace=True,
        validate_default=True,
    )
```

`ModeleBase` est la **classe parente de tous les modeles Pydantic** du systeme. Le prefixe `_` indique qu'il s'agit d'un composant interne, non exporte dans `__all__`.

Trois comportements imposes :

| Option | Effet |
|---|---|
| `strict=True` | Rejette les coercitions implicites. Un `int` passe a un champ `str` leve une `ValidationError`. Cela force chaque sous-projet a fournir des donnees proprement typees. |
| `str_strip_whitespace=True` | Supprime automatiquement les espaces en debut et fin de toutes les chaines. Empeche les erreurs liees aux espaces parasites dans les payloads JSON. |
| `validate_default=True` | Valide les valeurs par defaut elles-memes (ex: `{}`, `[]`). Garantit la coherence meme pour les champs optionnels. |

**Consequence importante** : la validation stricte interdit de passer une chaine brute `"UP"` a un champ `StatutService` depuis un `dict`. Chaque sous-projet qui recoit du JSON externe (APIs REST) doit utiliser un `BaseModel` standard (non strict) comme schema de requete, puis convertir explicitement les chaines vers les enums `StrEnum`. Ce piege est documente dans MEMORY.md sous la section du ServiceRegistry.

---

## 6. Enumerations -- `enums/`

Toutes les enumerations heritent de `enum.StrEnum` (Python 3.11+). Ce choix garantit :

- Serialisation JSON native (la valeur est directement une chaine).
- Comparaison directe avec des chaines (`StatutService.UP == "UP"` est `True`).
- Compatibilite avec Pydantic v2 sans configuration supplementaire.

### 6.1 `arbre.py` -- Cycle de vie des arbres de decision

```python
class StatutArbre(StrEnum):
    BROUILLON = "BROUILLON"   # En cours de conception (IHM)
    ACTIF     = "ACTIF"       # Publie et utilisable par le moteur
    INACTIF   = "INACTIF"     # Temporairement desactive
    ARCHIVE   = "ARCHIVE"     # Archive, non supprime

class TypeNoeud(StrEnum):
    CONDITION = "CONDITION"   # Branchement conditionnel (si/sinon)
    ACTION    = "ACTION"      # Production d'une commande de sortie
    FSM       = "FSM"         # Machine a etats finis encapsulee
    ROUTEUR   = "ROUTEUR"     # Routage vers des branches nommees
    REFERENCE = "REFERENCE"   # Reference a un autre arbre
```

`StatutArbre` represente le cycle de vie d'un arbre de decision : conception dans l'IHM (`BROUILLON`), publication dans le moteur runtime (`ACTIF`), mise en pause (`INACTIF`), ou retrait definitif (`ARCHIVE`).

`TypeNoeud` enumere les 5 types de noeuds possibles dans un arbre. Ces valeurs servent de **discriminateur** dans l'union `NoeudDecision` (voir section 7.6).

### 6.2 `ciblage.py` -- Modes de ciblage des destinataires

```python
class ModeCiblage(StrEnum):
    MEME_HOST  = "MEME_HOST"   # Meme machine physique
    LISTE      = "LISTE"       # Liste explicite de client_ids
    PLAGE_IP   = "PLAGE_IP"    # Plage d'adresses IP
    LIEU       = "LIEU"        # Lieu physique (salle, batiment)
    BROADCAST  = "BROADCAST"   # Tous les clients connectes
```

Utilise par le modele `Cibles` pour definir comment le systeme de sortie identifie les machines destinataires d'une commande de sortie.

### 6.3 `classification.py` -- Classification et priorite des commandes

```python
class Classification(StrEnum):
    FSM   = "FSM"     # Traitement par machine a etats (rapide)
    SLM   = "SLM"     # Traitement par Small Language Model (lent)
    BRUIT = "BRUIT"   # Signal non pertinent, ignore

class Priorite(StrEnum):
    HAUTE   = "HAUTE"
    NORMALE = "NORMALE"
    BASSE   = "BASSE"
```

`Classification` est attribuee par le DeciderInput lors de la phase de classification dynamique. Trois chemins possibles :

- **FSM** : la commande est reconnue et matchee contre un declencheur existant. Traitement rapide par le moteur d'interpretation.
- **SLM** : la commande n'est pas reconnue mais pourrait etre traitee par un modele de langage local (Small Language Model). Chemin lent.
- **BRUIT** : signal non pertinent (bruit ambiant, faux positif). La commande est abandonnee.

`Priorite` peut influencer l'ordonnancement du traitement.

### 6.4 `service.py` -- Services du systeme

```python
class StatutService(StrEnum):
    UP       = "UP"
    DOWN     = "DOWN"
    DEGRADED = "DEGRADED"

class TypeService(StrEnum):
    DECIDER     = "DECIDER"
    WORKER      = "WORKER"
    BUS         = "BUS"
    GATEWAY     = "GATEWAY"
    INTERPRETOR = "INTERPRETOR"
    CLIENT      = "CLIENT"
```

`StatutService` est utilise par le ServiceRegistry et les heartbeats. `TypeService` enumere les 6 categories de services du systeme. Le Registry utilise ces types pour la decouverte (`GET /decouvrir?type=WORKER&modalite=AUDIO`).

### 6.5 `session.py` -- Statut de session

```python
class StatutSession(StrEnum):
    CONNECTE   = "CONNECTE"
    DECONNECTE = "DECONNECTE"
    INACTIF    = "INACTIF"
```

Represente l'etat de connexion d'un client ou sous-client au systeme.

### 6.6 `source.py` -- Origine et modalite

```python
class SourceOrigine(StrEnum):
    CLIENT   = "CLIENT"     # Provient d'un client externe
    INTERNAL = "INTERNAL"   # Genere en interne par le systeme

class ModaliteType(StrEnum):
    AUDIO    = "AUDIO"      # Flux audio (microphone, haut-parleur)
    KEYBOARD = "KEYBOARD"   # Flux clavier (saisie texte)
```

`ModaliteType` est l'un des enums les plus utilises du systeme. Il determine le routage dans les EventBus (quel DeciderInput ou DeciderOutput appeler), le choix des Workers, et le ciblage des sorties. De nouvelles modalites seront ajoutees dans les iterations futures.

### 6.7 `strategie.py` -- Strategies d'orchestration des Deciders

```python
class StrategieDecider(StrEnum):
    SINGLE    = "SINGLE"     # Un seul worker
    RACE      = "RACE"       # Plusieurs workers en parallele, premier resultat
    CONSENSUS = "CONSENSUS"  # Plusieurs workers, vote majoritaire
    FALLBACK  = "FALLBACK"   # Workers en cascade, premier succes
```

Un Decider peut orchestrer ses Workers selon 4 strategies. `SINGLE` utilise un unique worker. `RACE` lance plusieurs workers en parallele et retient le plus rapide. `CONSENSUS` attend plusieurs resultats et choisit par vote. `FALLBACK` essaie les workers un par un jusqu'au premier succes.

### 6.8 `trace.py` -- Statut de trace

```python
class StatutTrace(StrEnum):
    EN_COURS = "EN_COURS"   # Commande en cours de traitement
    TERMINE  = "TERMINE"    # Traitement termine avec succes
    ERREUR   = "ERREUR"     # Erreur durant le traitement
```

Utilise par `TraceCommande` pour suivre le cycle de vie d'une commande a travers le systeme.

---

## 7. Modeles de donnees -- `models/`

Tous les modeles heritent de `ModeleBase` (validation stricte). Chaque modele est defini dans un fichier separe, regroupe par domaine fonctionnel.

### 7.1 `admin.py` -- Administrateur

```python
class Admin(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    login: str
    actif: bool = True
    date_creation: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
```

Modele minimal d'un administrateur. Les champs `id` et `date_creation` sont generes automatiquement. Le `login` est obligatoire. `actif` permet la desactivation logique.

### 7.2 `cibles.py` -- Ciblage des destinataires

```python
class Cibles(ModeleBase):
    mode: ModeCiblage
    clients_ids: list[str] | None = None
    plages_ip: list[str] | None = None
    lieu_id: str | None = None
    modalites_cibles: list[ModaliteType] | None = None
    exclure: list[str] | None = None
```

Definit **qui** recoit une commande de sortie. Le champ `mode` determine la strategie de resolution :

- `MEME_HOST` : meme machine que l'emetteur original.
- `LISTE` : utilise `clients_ids` pour cibler des clients specifiques.
- `PLAGE_IP` : utilise `plages_ip` pour cibler une plage reseau.
- `LIEU` : utilise `lieu_id` pour cibler tous les clients d'un lieu.
- `BROADCAST` : envoie a tous les clients.

Le champ `exclure` permet de retirer des clients de la cible. `modalites_cibles` restreint les modalites visees (ex: envoyer uniquement aux sorties AUDIO).

### 7.3 `commande_input.py` -- Commande d'entree (immutable)

```python
class ContexteCommande(ModeleBase):
    profil_id: str
    lieu_id: str
    etat_fsm: str | None = None
    metadata: dict = {}

class CommandeInput(ModeleBase):
    model_config = ConfigDict(frozen=True)

    id: UUID = Field(default_factory=uuid4)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source_id: str
    source_type: SourceOrigine
    modalite: ModaliteType
    classification: Classification | None = None
    confiance: float | None = Field(default=None, ge=0.0, le=1.0)
    contenu: str
    intention: str | None = None
    session_id: UUID
    contexte: ContexteCommande
    priorite: Priorite
    trace: list[str] = []
    payload_brut: bytes | None = None
```

`CommandeInput` est le modele central du flux d'entree. Il represente une commande captee par un client, normalisee et enrichie par le pipeline (EventBusInput -> DeciderInput -> Worker Input -> InterpretorAPI).

**Points cles :**

- **`frozen=True`** : le modele est immutable apres creation. Toute tentative de modification leve une erreur. Ce choix garantit l'integrite de la commande tout au long de son parcours dans le systeme (voir section 9.3).
- **`classification`** et **`confiance`** : initialement `None`, renseignes par le DeciderInput apres passage par le Worker et analyse du resultat.
- **`confiance`** : valeur entre 0.0 et 1.0 (contrainte `ge=0.0, le=1.0`), representant la certitude du Worker sur sa transcription/interpretation.
- **`payload_brut`** : donnees binaires brutes (ex: chunk audio WAV). Champ `bytes | None`, encode en base64 dans les requetes JSON non-strictes.
- **`trace`** : liste de chaines ajoutees par chaque service traverse, pour le debugging et l'observabilite.

`ContexteCommande` encapsule l'etat courant de l'utilisateur : profil actif, lieu physique, etat FSM courant (si le systeme est en pleine conversation multi-tours), et metadata additionnelle.

### 7.4 `commande_output.py` -- Commande de sortie

```python
class Destination(ModeleBase):
    client_id: str
    modalite: ModaliteType
    endpoint: str | None = None

class CommandeOutput(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    commande_input_id: UUID
    session_id: UUID
    modalite_cible: ModaliteType
    type_action: str
    contenu: str
    parametres: dict = {}
    destinations: list[Destination] = []
    priorite: Priorite
    arbre_source_id: UUID | None = None
    trace: list[str] = []
    payload_brut: bytes | None = None
```

`CommandeOutput` est le modele central du flux de sortie. Il est produit par l'InterpretorAPI lorsqu'un arbre de decision genere une action.

**Points cles :**

- **`commande_input_id`** : lien de tracabilite vers la commande d'entree qui a declenche cette sortie.
- **`modalite_cible`** : la modalite de sortie peut differer de la modalite d'entree (ex: entree AUDIO, sortie KEYBOARD).
- **`type_action`** : identifie l'action a effectuer (ex: `"PLAY_AUDIO"`, `"SEND_TEXT"`). Interprete par le DeciderOutput.
- **`destinations`** : liste resolue des destinataires concrets (apres resolution du `Cibles`).
- **`arbre_source_id`** : reference optionnelle a l'arbre de decision qui a produit cette sortie.

`Destination` identifie un destinataire individuel avec son `client_id`, sa `modalite` et optionnellement un `endpoint` HTTP direct.

### 7.5 `fsm.py` -- Machine a etats hierarchique

```python
class Transition(ModeleBase):
    etat_source: str
    etat_cible: str
    declencheur: str
    garde: str | None = None
    actions: list[dict] = []
    priorite: int = 0

class EtatFSM(ModeleBase):
    id: str
    nom: str
    sous_etats: list[EtatFSM] | None = None
    transitions: list[Transition] = []
    actions_entree: list[dict] = []
    actions_sortie: list[dict] = []
    timeout_ms: int | None = None

EtatFSM.model_rebuild()
```

Ces modeles representent une **machine a etats finis hierarchique** (pattern Harel Statechart). Ils sont utilises par l'InterpretorAPI pour maintenir l'etat conversationnel du systeme.

**`Transition`** : definit un arc entre deux etats. Le `declencheur` est le nom de l'evenement qui provoque la transition. La `garde` est une condition optionnelle (expression evaluable) qui doit etre vraie pour que la transition s'execute. Les `actions` sont executees pendant la transition. La `priorite` permet de departager les transitions concurrentes.

**`EtatFSM`** : represente un etat avec :

- **`sous_etats`** : permet l'imbrication (un etat peut contenir une sous-machine complete). C'est le pattern Harel Statechart.
- **`transitions`** : transitions sortantes de cet etat.
- **`actions_entree` / `actions_sortie`** : actions executees a l'entree ou la sortie de l'etat.
- **`timeout_ms`** : delai maximum dans cet etat avant transition automatique.

**Pattern auto-referentiel** : `EtatFSM` se reference lui-meme via `sous_etats: list[EtatFSM] | None`. Pydantic v2 gere cela grace au `from __future__ import annotations` (qui reporte l'evaluation des annotations) combine avec l'appel explicite `EtatFSM.model_rebuild()` en fin de module. Sans cet appel, la resolution du type echouerait car `EtatFSM` ne serait pas encore completement defini au moment de la declaration de `sous_etats`. Voir la section 9.2 pour plus de details sur ce pattern.

### 7.6 `noeud.py` -- Noeuds d'arbre de decision et union discriminee

Ce fichier definit les 5 variantes de noeuds, l'union discriminee `NoeudDecision`, et le modele `Declencheur`.

#### Les 5 variantes de noeuds

Chaque variante a un champ `type` avec un `Literal` correspondant, qui sert de discriminateur :

**`NoeudCondition`** (type = `"CONDITION"`) :
```python
class NoeudCondition(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    type: Literal["CONDITION"] = "CONDITION"
    expression: str           # Expression evaluable (condition)
    si_vrai: UUID             # ID du noeud suivant si True
    si_faux: UUID             # ID du noeud suivant si False
    on_erreur: UUID | None    # Noeud de fallback en cas d'erreur
    metadata: dict = {}
```
Noeud de branchement conditionnel. Evalue `expression` et redirige vers `si_vrai` ou `si_faux`.

**`NoeudAction`** (type = `"ACTION"`) :
```python
class NoeudAction(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    type: Literal["ACTION"] = "ACTION"
    modalite_cible: ModaliteType   # Modalite de sortie visee
    type_action: str               # Type d'action (ex: "PLAY_AUDIO")
    parametres: dict = {}          # Parametres specifiques
    cibles: Cibles                 # Ciblage des destinataires
    suivant: UUID | None           # Noeud suivant (optionnel)
    on_erreur: UUID | None
    metadata: dict = {}
```
Noeud qui produit une `CommandeOutput`. C'est le noeud terminal le plus courant. Il definit la `modalite_cible`, le `type_action`, et les `cibles` (qui recevra la sortie).

**`NoeudFSM`** (type = `"FSM"`) :
```python
class NoeudFSM(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    type: Literal["FSM"] = "FSM"
    etats: list[EtatFSM]           # Liste des etats de la FSM
    etat_initial: str              # ID de l'etat de depart
    transitions: list[Transition]  # Transitions globales
    suivant: UUID | None
    on_erreur: UUID | None
    metadata: dict = {}
```
Noeud qui encapsule une machine a etats complete. Permet de modeliser des interactions multi-tours (conversations, sequences de commandes).

**`NoeudRouteur`** (type = `"ROUTEUR"`) :
```python
class NoeudRouteur(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    type: Literal["ROUTEUR"] = "ROUTEUR"
    branches: dict[str, UUID]      # Nom de branche -> ID du noeud cible
    on_erreur: UUID | None
    metadata: dict = {}
```
Noeud de routage multi-voies. Contrairement a `NoeudCondition` (binaire), il peut avoir N branches nommees.

**`NoeudReference`** (type = `"REFERENCE"`) :
```python
class NoeudReference(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    type: Literal["REFERENCE"] = "REFERENCE"
    arbre_cible_id: UUID           # ID de l'arbre de decision cible
    on_erreur: UUID | None
    metadata: dict = {}
```
Noeud qui delegue l'execution a un autre arbre de decision. Permet la composition et la reutilisation d'arbres.

#### L'union discriminee `NoeudDecision`

```python
NoeudDecision = Annotated[
    NoeudCondition | NoeudAction | NoeudFSM | NoeudRouteur | NoeudReference,
    Field(discriminator="type"),
]
```

`NoeudDecision` est un **alias de type** (pas une classe) qui utilise le pattern Pydantic v2 d'**union discriminee** (`discriminated union`). Le champ `type` de chaque variante, declare avec `Literal[...]`, sert de discriminateur. Pydantic examine la valeur de `type` dans le JSON entrant pour determiner quelle variante instancier, sans essayer chaque type un par un.

Avantages : deserialization O(1) au lieu de O(n), messages d'erreur precis, et documentation automatique dans les schemas OpenAPI.

Voir la section 9.1 pour les details techniques.

#### `Declencheur`

```python
class Declencheur(ModeleBase):
    source: SourceOrigine | None = None
    modalite: ModaliteType | None = None
    pattern: str
    contexte_filtre: dict | None = None
    priorite: int = 0
```

`Declencheur` definit les conditions sous lesquelles un noeud publie est active. Le `pattern` est matche contre le `contenu` de la `CommandeInput` entrante. Les filtres `source` et `modalite` permettent de restreindre le declenchement a certains types d'entree. `contexte_filtre` ajoute des conditions sur le `ContexteCommande`. La `priorite` departage les declencheurs concurrents.

### 7.7 `noeud_publie.py` -- Noeud publie (runtime)

```python
class NoeudPublie(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    noeud: NoeudDecision
    actif: bool = True
    priorite: int = 0
    exclusif: bool = False
    declencheurs: list[Declencheur] = []
    version_publiee: int = 1
    version_design: int = 1
    date_publication: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
```

`NoeudPublie` est l'enveloppe runtime d'un noeud de decision. Il ajoute les metadonnees necessaires a l'execution :

- **`noeud`** : le `NoeudDecision` lui-meme (union discriminee).
- **`actif`** : active/desactive sans supprimer.
- **`exclusif`** : si `True`, ce noeud bloque l'evaluation des noeuds suivants lorsqu'il matche.
- **`declencheurs`** : liste de `Declencheur` qui determinent quand ce noeud est active.
- **`version_publiee` / `version_design`** : gestion du versionning entre l'IHM (design) et le runtime (publication).

### 7.8 `profil.py` -- Profil et Lieu

```python
class Profil(ModeleBase):
    id: str
    nom: str
    modalites_actives: list[ModaliteType]
    config_deciders: dict = {}
    config_interpretor: dict = {}
    metadata: dict = {}

class Lieu(ModeleBase):
    id: str
    nom: str
    profil_defaut: str
    contraintes: dict = {}
    metadata: dict = {}
```

`Profil` represente une configuration utilisateur. Il definit quelles modalites sont actives (`AUDIO`, `KEYBOARD`...) et stocke les configurations specifiques aux Deciders et a l'Interpretor.

`Lieu` represente un espace physique (piece, batiment). Chaque lieu a un profil par defaut et peut definir des contraintes (ex: interdire le volume sonore eleve).

### 7.9 `service.py` -- Information de service

```python
class ServiceInfo(ModeleBase):
    id: str
    nom: str
    type_service: TypeService
    modalite: ModaliteType | None = None
    endpoint: str
    statut: StatutService
    version: str
    capacites: dict = {}
    timestamp_enregistrement: datetime = Field(...)
    timestamp_heartbeat: datetime = Field(...)
```

`ServiceInfo` est le modele d'enregistrement d'un service dans le `XorgServiceRegistry`. Chaque service du systeme s'enregistre avec ces informations.

**Points cles :**

- **`type_service`** : categorie du service (`DECIDER`, `WORKER`, `BUS`, etc.).
- **`modalite`** : optionnelle. Les services specifiques a une modalite (Deciders, Workers) la renseignent ; les services transverses (Gateway, Registry) la laissent a `None`.
- **`capacites`** : dictionnaire flexible pour les metadata specifiques. Exemples : `{"direction": "INPUT"}` pour un DeciderInput, `{"techno": "whisper", "direction": "INPUT"}` pour un Worker STT.
- **Deux timestamps** : `timestamp_enregistrement` (date d'inscription initiale) et `timestamp_heartbeat` (dernier signe de vie). Le Registry utilise `timestamp_heartbeat` pour detecter les services DOWN.

### 7.10 `session.py` -- Session et sous-clients

```python
class DirectionSubClient(StrEnum):
    SENDER      = "SENDER"       # Flux entrant (capteur)
    INTERPRETOR = "INTERPRETOR"  # Flux sortant (actuateur)

class SubClientInfo(ModeleBase):
    modalite: ModaliteType
    direction: DirectionSubClient
    endpoint: str
    statut: StatutSession

class Session(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    client_host: str
    client_id: str
    sub_clients: list[SubClientInfo] = []
    profil_id: str
    lieu_id: str | None = None
    timestamp_connexion: datetime = Field(...)
    timestamp_activite: datetime = Field(...)
    metadata: dict = {}
```

Le modele `Session` represente la connexion d'un `XorgUnifiedClient` (orchestrateur client unique par machine) au systeme.

**`DirectionSubClient`** : note -- cet enum est defini directement dans `session.py` et non dans `enums/`, car il est specifique au modele de session. Il distingue les sous-clients capteurs (`SENDER`, flux d'entree) des actuateurs (`INTERPRETOR`, flux de sortie).

**`SubClientInfo`** : represente un flux individuel au sein d'un client. Par exemple, un client sur une machine pourrait avoir un sous-client `AUDIO/SENDER` (microphone), un sous-client `AUDIO/INTERPRETOR` (haut-parleur) et un sous-client `KEYBOARD/SENDER` (clavier).

**`Session`** : lie le client physique (`client_host`, `client_id`) a ses sous-clients, son profil et son lieu. Le `timestamp_activite` est mis a jour a chaque interaction pour detecter l'inactivite.

### 7.11 `trace.py` -- Trace d'execution

```python
class TraceCommande(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    commande_input_id: UUID
    commande_output_ids: list[UUID] = []
    session_id: UUID
    timestamp_reception: datetime = Field(...)
    timestamp_fin: datetime | None = None
    noeuds_traverses: list[str] = []
    statut: StatutTrace
    duree_ms: int | None = None
    metadata: dict = {}
```

`TraceCommande` fournit une vue complete du parcours d'une commande dans le systeme, de la reception a la livraison.

- **`commande_input_id`** : la commande d'entree tracee.
- **`commande_output_ids`** : les N commandes de sortie produites (une entree peut produire plusieurs sorties).
- **`noeuds_traverses`** : liste ordonnee des noeuds de l'arbre de decision traverses.
- **`duree_ms`** : temps de traitement total en millisecondes.

### 7.12 `worker.py` -- Requete et resultat Worker

```python
class WorkerRequest(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    commande_input_id: UUID
    modalite: ModaliteType
    payload: bytes | str
    config: dict = {}
    timestamp: datetime = Field(...)

class WorkerResult(ModeleBase):
    id: UUID = Field(default_factory=uuid4)
    request_id: UUID
    worker_id: str
    succes: bool
    contenu: str | None = None
    confiance: float = Field(default=0.0, ge=0.0, le=1.0)
    duree_ms: int
    erreur: str | None = None
    metadata: dict = {}
```

**`WorkerRequest`** : requete envoyee par un Decider a un Worker. Le `payload` accepte `bytes` (donnees binaires, ex: audio WAV) ou `str` (texte). Le `config` permet de passer des parametres specifiques au worker (ex: langue, modele a utiliser).

**`WorkerResult`** : resultat retourne par le Worker. Le champ `confiance` (0.0 a 1.0) est central pour la classification dynamique du DeciderInput. Le `worker_id` identifie quel worker a produit ce resultat (utile avec les strategies `RACE` ou `CONSENSUS`). Le `duree_ms` permet le monitoring des performances.

---

## 8. Interfaces abstraites -- `interfaces/`

Les 5 interfaces sont des **ABC (Abstract Base Classes) asynchrones**. Elles definissent les contrats que chaque sous-projet doit implementer. Toutes les methodes sont `async` car le systeme est entierement asynchrone (FastAPI + asyncio).

### 8.1 `decider.py` -- IDecider

```python
class IDecider(ABC):
    async def traiter(self, commande: CommandeInput | CommandeOutput) -> WorkerResult
    async def strategie(self) -> StrategieDecider
    async def workers_disponibles(self) -> list[ServiceInfo]
    async def configurer(self, strategie: StrategieDecider, config: dict) -> None
```

Contrat pour les Deciders (Input et Output). Un Decider orchestre des Workers selon une strategie configurable.

- **`traiter`** : point d'entree principal. Accepte une `CommandeInput` (cote Input) ou une `CommandeOutput` (cote Output). Orchestre le(s) Worker(s) et retourne le resultat consolide.
- **`strategie`** : retourne la strategie d'orchestration courante (`SINGLE`, `RACE`, `CONSENSUS`, `FALLBACK`).
- **`workers_disponibles`** : interroge le ServiceRegistry pour obtenir la liste des Workers UP compatibles.
- **`configurer`** : permet de changer la strategie a chaud, sans redemarrage.

### 8.2 `interpreteur.py` -- IInterpreteur

```python
class IInterpreteur(ABC):
    async def interpreter(self, commande: CommandeInput) -> list[CommandeOutput]
    async def charger_noeuds(self, noeuds: list[NoeudPublie]) -> None
    async def valider(self, noeud: NoeudPublie) -> list[str]
```

Contrat du moteur d'interpretation (InterpretorAPI, pivot central du systeme).

- **`interpreter`** : recoit une `CommandeInput` classifiee et produit N `CommandeOutput` en traversant les arbres de decision actifs.
- **`charger_noeuds`** : hot-reload des noeuds actifs (appele au demarrage et lors de publications/depublications).
- **`valider`** : verifie la coherence structurelle d'un noeud. Retourne une liste vide si tout est correct, sinon la liste des erreurs detectees.

### 8.3 `registre_arbres.py` -- IRegistreArbres

```python
class IRegistreArbres(ABC):
    async def charger_actifs(self) -> list[NoeudPublie]
    async def sauvegarder(self, noeud: NoeudPublie) -> None
    async def publier(self, noeud_id: UUID) -> None
    async def depublier(self, noeud_id: UUID) -> None
    async def supprimer(self, noeud_id: UUID) -> None
    async def historique(self, noeud_id: UUID) -> list[NoeudPublie]
    async def chercher(self, filtre: dict) -> list[NoeudPublie]
```

Contrat pour la persistence des noeuds publies. Implementee par l'InterpretorAPI qui stocke les noeuds en PostgreSQL.

- **`charger_actifs`** : charge tous les noeuds `actif=True` (au demarrage du moteur).
- **`sauvegarder` / `supprimer`** : CRUD basique.
- **`publier` / `depublier`** : active ou desactive un noeud dans le runtime.
- **`historique`** : retourne toutes les versions d'un noeud (versionning).
- **`chercher`** : recherche par filtres (modalite, type, etc.).

### 8.4 `registre_services.py` -- IRegistreServices

```python
class IRegistreServices(ABC):
    async def enregistrer(self, service: ServiceInfo) -> None
    async def desinscrire(self, service_id: str) -> None
    async def decouvrir(self, type: TypeService, modalite: ModaliteType | None = None) -> list[ServiceInfo]
    async def heartbeat(self, service_id: str) -> None
    async def health(self, service_id: str) -> StatutService
```

Contrat du ServiceRegistry. Implementee par `XorgServiceRegistry`.

- **`enregistrer`** : enregistre ou met a jour un service (upsert).
- **`desinscrire`** : retire un service du registre.
- **`decouvrir`** : recherche des services par type et modalite optionnelle. Point d'entree cle pour le routage dynamique.
- **`heartbeat`** : met a jour le `timestamp_heartbeat` d'un service.
- **`health`** : retourne le `StatutService` courant.

### 8.5 `worker.py` -- IWorker

```python
class IWorker(ABC):
    async def info(self) -> ServiceInfo
    async def traiter(self, request: WorkerRequest) -> WorkerResult
    async def traiter_stream(self, request: WorkerRequest) -> AsyncIterator[WorkerResult]
    async def health(self) -> bool
```

Contrat pour les Workers (Whisper STT, Coqui TTS, etc.).

- **`info`** : retourne les informations d'enregistrement pour le ServiceRegistry.
- **`traiter`** : traitement unitaire (une requete, un resultat).
- **`traiter_stream`** : traitement en streaming. Utilise `AsyncIterator[WorkerResult]` pour emettre des resultats incrementaux (ex: transcription progressive d'un flux audio). Le `yield` dans le corps de la methode est necessaire pour que Python reconnaisse cette methode comme un generateur asynchrone.
- **`health`** : verification de sante. Retourne `True` si le worker est operationnel.

---

## 9. Patterns techniques cles

### 9.1 Union discriminee (Discriminated Union)

```python
NoeudDecision = Annotated[
    NoeudCondition | NoeudAction | NoeudFSM | NoeudRouteur | NoeudReference,
    Field(discriminator="type"),
]
```

Ce pattern Pydantic v2 permet de deserialiser un JSON polymorphe en O(1). Pydantic examine le champ `type` du JSON et instancie directement la bonne variante. Chaque variante declare son `type` via `Literal["..."]`, ce qui garantit unicite et exhaustivite.

Usage typique (deserialization) :

```python
data = {"type": "ACTION", "modalite_cible": "AUDIO", ...}
noeud = TypeAdapter(NoeudDecision).validate_python(data)
# -> Retourne un NoeudAction
```

Ce pattern est utilise dans `NoeudPublie.noeud` et donc dans tous les endpoints REST de l'InterpretorAPI.

### 9.2 Modele auto-referentiel (Self-referential Model)

```python
from __future__ import annotations  # Crucial: reporte l'evaluation des annotations

class EtatFSM(ModeleBase):
    sous_etats: list[EtatFSM] | None = None  # Reference a soi-meme

EtatFSM.model_rebuild()  # Crucial: reconstruit le schema apres definition complete
```

Deux mecanismes cooperent :

1. `from __future__ import annotations` transforme toutes les annotations en chaines (PEP 563). Ainsi, `list[EtatFSM]` n'est pas evalue au moment de la definition de la classe (ou `EtatFSM` n'est pas encore completement defini).
2. `model_rebuild()` force Pydantic a re-evaluer toutes les annotations et a reconstruire le schema JSON complet. Cet appel **doit** etre fait apres la definition de la classe.

Ce pattern permet de modeliser des structures hierarchiques (arbres, sous-etats, etc.) sans contourner le systeme de types.

### 9.3 Modele immutable (Frozen Model)

```python
class CommandeInput(ModeleBase):
    model_config = ConfigDict(frozen=True)
```

`frozen=True` rend le modele immutable apres creation. Pydantic genere un `__hash__` et rend toutes les proprietes en lecture seule. Toute tentative d'assignation leve une `ValidationError`.

Ce choix de design garantit qu'une `CommandeInput`, une fois creee, traverse tout le pipeline sans etre alteree. Cela simplifie le raisonnement sur les donnees et elimine une categorie entiere de bugs lies aux mutations inattendues.

Note : `frozen=True` etend le `model_config` de `ModeleBase` (qui a deja `strict=True`, etc.). Les deux configurations fusionnent.

### 9.4 StrEnum pour la serialisation JSON native

```python
class StatutService(StrEnum):
    UP = "UP"
```

Tous les enums utilisent `enum.StrEnum` (Python 3.11+). Cela signifie que chaque valeur d'enum est simultanement une instance d'`enum` et une `str`. Consequences :

- Serialisation JSON : `json.dumps({"statut": StatutService.UP})` produit `{"statut": "UP"}` sans encodeur custom.
- Pydantic v2 : deserialization et validation natives.
- Comparaison : `StatutService.UP == "UP"` est `True`.
- Compatible avec PostgreSQL (stockage direct en texte).

### 9.5 Validation stricte vs schemas de requete

La validation `strict=True` de `ModeleBase` interdit les coercitions implicites. Cela pose un piege pour les APIs REST :

```python
# Ceci echoue en mode strict :
ServiceInfo(type_service="WORKER", ...)  # str au lieu de TypeService

# Ceci fonctionne :
ServiceInfo(type_service=TypeService.WORKER, ...)
```

La solution adoptee dans le systeme : chaque API REST (ServiceRegistry, InterpretorAPI, etc.) definit un **schema de requete non strict** (`BaseModel` standard, pas `ModeleBase`) qui accepte les chaines, puis convertit explicitement vers les enums. Exemple :

```python
class ServiceEnregistrementRequete(BaseModel):  # Non strict
    type_service: str  # Accepte "WORKER" en chaine

    def vers_service_info(self) -> ServiceInfo:
        return ServiceInfo(
            type_service=TypeService(self.type_service),  # Conversion explicite
            ...
        )
```

### 9.6 Champs avec valeurs par defaut generees

Plusieurs modeles utilisent `Field(default_factory=...)` pour generer des valeurs uniques a l'instanciation :

```python
id: UUID = Field(default_factory=uuid4)              # UUID unique
timestamp: datetime = Field(
    default_factory=lambda: datetime.now(timezone.utc) # Horodatage UTC
)
```

Combine avec `validate_default=True`, ces valeurs par defaut sont elles-memes validees par Pydantic, garantissant la coherence.

### 9.7 Champs bytes et payload_brut

```python
payload_brut: bytes | None = None  # Dans CommandeInput et CommandeOutput
payload: bytes | str               # Dans WorkerRequest
```

Les champs `bytes` sont utilises pour transporter des donnees binaires (chunks audio, images, etc.). En mode JSON, Pydantic v2 encode les `bytes` en base64 automatiquement. Les APIs REST qui recoivent du JSON non-strict doivent gerer l'encodage/decodage base64 explicitement.

---

## 10. Role dans l'architecture globale

XorgCoreModels est la **dependance transversale** de tout le systeme XorgAssiste. Chaque sous-projet la reference comme dependance locale dans son `pyproject.toml`.

```
                        XorgCoreModels
                              |
          +-------+-------+---+---+-------+-------+
          |       |       |       |       |       |
     Registry  Gateway  BusIn  BusOut  Interpretor  ...
          |       |       |       |       |
          +-------+-------+---+---+-------+
                              |
                     Deciders + Workers
                              |
                       UnifiedClient
```

### Dependance par categorie

| Sous-projet | Utilise (enums) | Utilise (modeles) | Implemente (interfaces) |
|---|---|---|---|
| XorgServiceRegistry | TypeService, StatutService, ModaliteType | ServiceInfo | IRegistreServices |
| XorgGatewayAPI | TypeService, StatutService | ServiceInfo | -- |
| XorgEventBusInputAPI | ModaliteType, TypeService | CommandeInput | -- |
| XorgEventBusOutputAPI | ModaliteType, TypeService | CommandeOutput, Destination | -- |
| XorgCommandeInterpretorAPI | Tous | CommandeInput, CommandeOutput, NoeudPublie, NoeudDecision, EtatFSM, Transition, Declencheur, TraceCommande | IInterpreteur, IRegistreArbres |
| DeciderInput (Audio) | Classification, ModaliteType, StrategieDecider | CommandeInput, WorkerRequest, WorkerResult, ServiceInfo | IDecider |
| DeciderOutput (Audio) | Classification, ModaliteType, StrategieDecider | CommandeOutput, WorkerRequest, WorkerResult, ServiceInfo | IDecider |
| Workers (Whisper, Coqui, ...) | ModaliteType | WorkerRequest, WorkerResult, ServiceInfo | IWorker |
| XorgUnifiedClient | ModaliteType, StatutSession | Session, SubClientInfo, CommandeInput | -- |
| IHM (XorgIHM) | StatutArbre, TypeNoeud, tous | NoeudPublie, NoeudDecision (5 variantes), Profil, Lieu, Admin, etc. | -- |

### Flux typique des modeles

1. Le client capture des donnees brutes et cree une `CommandeInput` partielle.
2. Le EventBusInput route vers le DeciderInput par `modalite`.
3. Le DeciderInput cree une `WorkerRequest`, l'envoie au Worker.
4. Le Worker retourne un `WorkerResult` avec `contenu` et `confiance`.
5. Le DeciderInput enrichit la `CommandeInput` (classification, confiance) et l'envoie a l'InterpretorAPI.
6. L'InterpretorAPI traverse les `NoeudPublie` (arbres de decision) et produit N `CommandeOutput`.
7. Chaque `CommandeOutput` est envoyee au DeciderOutput correspondant (par `modalite_cible`).
8. Le DeciderOutput orchestre les Workers de sortie via `WorkerRequest` / `WorkerResult`.
9. Le EventBusOutput livre aux `Destination` finales.
10. Une `TraceCommande` est persistee pour chaque parcours complet.

---

## 11. Conventions et regles de contribution

### Nommage

- Classes en francais, PascalCase : `CommandeInput`, `NoeudCondition`, `StatutArbre`.
- Champs en francais, snake_case : `modalite_cible`, `timestamp_heartbeat`, `sous_etats`.
- Interfaces prefixees par `I` : `IDecider`, `IWorker`, `IRegistreServices`.
- Fichiers en francais, snake_case : `commande_input.py`, `noeud_publie.py`.
- Modules internes prefixes par `_` : `_base.py`.

### Regles de validation

- Tout modele herite de `ModeleBase` (strict, strip, validate_default).
- Les UUID sont generes par `uuid4` via `default_factory`.
- Les timestamps sont UTC (`datetime.now(timezone.utc)`).
- Les floats de confiance sont bornes : `Field(ge=0.0, le=1.0)`.
- Les listes par defaut sont des listes vides `[]`, jamais `None` (sauf si l'absence a un sens semantique distinct de "vide").
- Les dictionnaires par defaut sont des dicts vides `{}`.

### Ajout d'un nouvel enum

1. Creer le fichier dans `enums/`.
2. Utiliser `StrEnum` comme classe parente.
3. L'ajouter au `__init__.py` de `enums/` et au `__init__.py` racine + `__all__`.

### Ajout d'un nouveau modele

1. Creer le fichier dans `models/`.
2. Heriter de `ModeleBase`.
3. L'ajouter au `__init__.py` de `models/` et au `__init__.py` racine + `__all__`.
4. Si le modele est auto-referentiel, utiliser `from __future__ import annotations` et appeler `MonModele.model_rebuild()` en fin de fichier.

### Ajout d'une nouvelle interface

1. Creer le fichier dans `interfaces/`.
2. Heriter de `ABC`.
3. Toutes les methodes doivent etre `async` et `@abstractmethod`.
4. L'ajouter au `__init__.py` de `interfaces/` et au `__init__.py` racine + `__all__`.

### Tests

- Tous les tests dans `tests/`, lances par `pytest`.
- Mode `asyncio_mode = "auto"` : pas besoin de `@pytest.mark.asyncio`.
- Les tests sont internes a XorgCoreModels (pas de mock externe necessaire, pas de base de donnees).
- Objectif : couverture exhaustive des validations, serialisations, et cas d'erreur.
