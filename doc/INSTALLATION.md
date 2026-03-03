# Guide d'installation — XorgUnifiedClient

## Pre-requis

- **Python** : 3.12+
- **uv** : gestionnaire de dependances (`pip install uv`)
- **Systeme** : Windows 10/11 (teste), Linux/macOS possible
- **Materiel optionnel** : microphone (pour capteur audio), haut-parleurs (pour interpreteur audio)

Le serveur XorgAssiste doit etre accessible sur le reseau (voir section Configuration).

---

## 1. Installation

### Depuis les sources (developpement)

```bash
cd clients/XorgUnifiedClient
uv sync
```

Ceci installe toutes les dependances, y compris les sub-clients et le SDK en mode editable.

### Avec PyInstaller (production / .exe)

```bash
cd clients/XorgUnifiedClient
uv sync
uv run pyinstaller --onefile --windowed src/xorg_unified_client/__main__.py --name XorgClient
```

Le `.exe` est genere dans `dist/XorgClient.exe`. Copier ce fichier + `config.toml` sur le poste cible.

---

## 2. Configuration

Le fichier `config.toml` doit se trouver a cote de l'executable (ou dans le repertoire du projet pour le dev).

### Fichier config.toml

```toml
[client]
# Identifiant unique de ce poste client.
# Chaque machine doit avoir un id different.
id = "poste-accueil-1"

[auth]
# URL du service d'authentification XorgAuthService.
# Remplacer localhost par l'IP du serveur si le client est sur un autre poste.
url = "http://192.168.1.100:8006"

[bus_input]
# URL du EventBusInput pour envoyer les commandes.
# Remplacer localhost par l'IP du serveur.
url = "http://192.168.1.100:8002"

[registry]
# URL du ServiceRegistry pour l'enregistrement et la decouverte.
# Remplacer localhost par l'IP du serveur.
url = "http://192.168.1.100:8001"

[callback]
# Port de base pour les serveurs callback sur CE poste.
# Les sub-clients interpreteurs ecoutent sur ce port (et suivants).
# Le serveur doit pouvoir atteindre ce port pour livrer les reponses.
# Si plusieurs clients sur la meme machine, utiliser des port_base differents.
port_base = 9000

[audio]
# Mode de capture audio :
#   PUSH_TO_TALK = parler en maintenant un bouton (ou hotkey)
#   CONTINUOUS   = detection automatique de la voix (VAD)
mode = "PUSH_TO_TALK"

# Dossier local pour le cache des fichiers audio recus.
# Chemin relatif (par rapport a l'executable) ou absolu.
cache_dir = "cache/audio"
```

### Que mettre comme IP ?

| Parametre | Quoi mettre | Exemple |
|-----------|-------------|---------|
| `auth.url` | IP:port du serveur XorgAuthService | `http://192.168.1.100:8006` |
| `bus_input.url` | IP:port du serveur EventBusInput | `http://192.168.1.100:8002` |
| `registry.url` | IP:port du serveur ServiceRegistry | `http://192.168.1.100:8001` |

**Cas simple** : si tout est sur la meme machine, laisser `localhost`.

**Cas multi-postes** : remplacer `localhost` par l'IP du serveur central dans les 3 URLs.
L'IP est celle de la machine qui fait tourner les services backend XorgAssiste.

> Pour connaitre l'IP du serveur : `ipconfig` (Windows) ou `ip addr` (Linux).

### Ports serveur (reference)

| Port | Service | Role |
|------|---------|------|
| 8000 | XorgGatewayAPI | Point d'entree (IHM, proxy) |
| 8001 | XorgServiceRegistry | Enregistrement/decouverte |
| 8002 | XorgEventBusInput | Reception des commandes |
| 8003 | XorgEventBusOutput | Livraison des sorties |
| 8004 | XorgInterpretorAPI | Moteur FSM |
| 8006 | XorgAuthService | Authentification |
| 8007 | DeciderOutputAudio | Routage sortie audio |
| 8008 | WorkerAudioFSM | Lecture audio pre-stocke |
| 8009 | WorkerAudioTTS | Generation TTS |

---

## 3. Pare-feu et reseau

### Sur le serveur

Ouvrir les ports 8001, 8002, 8006 en entree (TCP) pour que les clients puissent se connecter.

### Sur le poste client

Ouvrir le port `callback.port_base` (9000 par defaut) en entree pour que le serveur puisse livrer les reponses audio/clavier au client.

```
Regle pare-feu : Autoriser TCP entrant sur port 9000 (et 9001, 9002...)
```

> **Windows** : Panneau de configuration > Pare-feu Windows Defender > Regles de trafic entrant > Nouvelle regle > Port > TCP > 9000

---

## 4. Lancement

### Mode developpement

```bash
cd clients/XorgUnifiedClient
uv run python -m xorg_unified_client
```

### Mode production (.exe)

Double-cliquer sur `XorgClient.exe` (le `config.toml` doit etre dans le meme dossier).

### Flow utilisateur

1. **Login** : saisir nom d'utilisateur + mot de passe (compte cree dans l'IHM)
2. **Configuration capteurs** : cocher les capteurs a activer
   - Clavier Sender : envoi de texte via hotkey `Ctrl+Shift+X`
   - Audio Sender : capture micro (push-to-talk ou continu)
   - Clavier Interpretor : simulation de frappes (reponses texte)
   - Audio Interpretor : lecture audio (reponses vocales)
3. **Run** : l'application se minimise dans la barre des taches (system tray)
4. **Tray** : clic droit > Statut / Arreter / Quitter

---

## 5. Deploiement multi-postes

Pour deployer sur N postes :

1. Generer le `.exe` une seule fois
2. Copier `XorgClient.exe` + `config.toml` sur chaque poste
3. Sur chaque poste, editer `config.toml` :
   - Mettre un `client.id` unique (ex: `"poste-accueil-1"`, `"poste-accueil-2"`)
   - Mettre l'IP du serveur central dans `auth.url`, `bus_input.url`, `registry.url`
   - Ajuster `callback.port_base` si plusieurs clients sur la meme machine
4. Verifier que le reseau/pare-feu autorise la communication

### Exemple pour 2 postes

**Poste 1** (`config.toml`) :
```toml
[client]
id = "poste-accueil-1"

[auth]
url = "http://192.168.1.100:8006"

[bus_input]
url = "http://192.168.1.100:8002"

[registry]
url = "http://192.168.1.100:8001"

[callback]
port_base = 9000
```

**Poste 2** (`config.toml`) :
```toml
[client]
id = "poste-accueil-2"

[auth]
url = "http://192.168.1.100:8006"

[bus_input]
url = "http://192.168.1.100:8002"

[registry]
url = "http://192.168.1.100:8001"

[callback]
port_base = 9000
```

---

## 6. Diagnostic

### Le client ne se connecte pas

1. Verifier que les services backend tournent (`curl http://SERVEUR:8001/health`)
2. Verifier l'IP dans `config.toml`
3. Verifier le pare-feu (ports 8001, 8002, 8006 ouverts sur le serveur)

### Pas de reponse audio/clavier

1. Verifier que le port callback (9000) est accessible depuis le serveur
2. Tester : depuis le serveur, `curl http://IP_CLIENT:9000/health`
3. Verifier le pare-feu du poste client

### Erreur "Registry indisponible"

Le ServiceRegistry n'est pas joignable. Verifier :
- L'URL dans `config.toml` est correcte
- Le service tourne (`curl http://SERVEUR:8001/health`)
- Pas de probleme reseau/pare-feu

### Logs

Les logs s'affichent dans la console en mode dev. En mode `.exe`, ajouter un fichier de log :

```bash
XorgClient.exe > log.txt 2>&1
```
