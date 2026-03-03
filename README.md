# XorgUnifiedClient

Client desktop pour le systeme **XorgAssiste** — orchestrateur local installe sur chaque poste client.

Application PyQt6 avec system tray, login, configuration des capteurs et communication avec le serveur XorgAssiste.

## Fonctionnalites

- **Login** : authentification utilisateur
- **Configuration capteurs** : choix des sous-systemes a activer
  - Clavier Sender : envoi de texte via hotkey (`Ctrl+Shift+X`)
  - Audio Sender : capture micro (push-to-talk ou detection automatique)
  - Clavier Interpretor : simulation de frappes (reponses texte)
  - Audio Interpretor : lecture audio (reponses vocales + cache local)
- **System tray** : icone dans la barre des taches avec menu contextuel
- **Enregistrement automatique** au ServiceRegistry du serveur

## Pre-requis

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (gestionnaire de dependances)

## Installation

```bash
git clone https://github.com/FagnoLoic/XorgUnifiedClient.git
cd XorgUnifiedClient
uv sync
```

## Configuration

Editer `config.toml` pour pointer vers votre serveur XorgAssiste :

```toml
[client]
id = "mon-poste-1"       # Identifiant unique de ce poste

[auth]
url = "http://IP_SERVEUR:8006"    # Service d'authentification

[bus_input]
url = "http://IP_SERVEUR:8002"    # EventBusInput

[registry]
url = "http://IP_SERVEUR:8001"    # ServiceRegistry

[callback]
port_base = 9000                   # Port callback (ouvrir dans le pare-feu)

[audio]
mode = "PUSH_TO_TALK"             # ou "CONTINUOUS"
cache_dir = "cache/audio"
```

Remplacez `IP_SERVEUR` par l'adresse IP de la machine qui heberge les services backend XorgAssiste.

> Si tout tourne sur la meme machine, laissez `localhost`.

## Lancement

```bash
uv run python -m xorg_unified_client
```

## Creer un .exe (Windows)

```bash
uv run pyinstaller --onefile --windowed src/xorg_unified_client/__main__.py --name XorgClient
```

Le `.exe` est genere dans `dist/XorgClient.exe`. Copier ce fichier + `config.toml` sur le poste cible.

## Documentation complete

Voir [doc/INSTALLATION.md](doc/INSTALLATION.md) pour le guide complet (pare-feu, deploiement multi-postes, diagnostic).

## Architecture

```
XorgUnifiedClient/
├── config.toml              # Configuration du poste
├── src/xorg_unified_client/ # Application principale
│   ├── app.py               # Fenetre PyQt6 + flow login/config/tray
│   ├── orchestrateur.py     # Gestion cycle de vie sub-clients
│   ├── tray.py              # Icone system tray
│   ├── pages/               # Login, Config, Status
│   └── widgets/             # Popup clavier
├── libs/
│   ├── shared/              # XorgClientSDK + XorgCoreModels
│   └── sub-clients/         # 4 sub-clients (keyboard/audio x sender/interpretor)
└── tests/
```

## Licence

Projet prive — XorgAssiste
