# MR-SUNG-CHAT - Telegram Bug Bot

Un bot Telegram pour gérer et suivre les bugs en temps réel.

## Fonctionnalités

- 🐛 Créer et signaler des bugs
- 📋 Consulter la liste des bugs
- ✏️ Mettre à jour le statut des bugs
- 🔔 Notifications en temps réel
- 💾 Persistent storage avec SQLite

## Installation

### Prérequis
- Python 3.8+
- Un token Telegram Bot (obtenu via @BotFather sur Telegram)

### Setup

```bash
# Cloner le repository
git clone https://github.com/xxxjinwoo/MR-SUNG-CHAT-.git
cd MR-SUNG-CHAT-

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt
```

### Configuration

Créer un fichier `.env` à la racine du projet :

```env
TELEGRAM_TOKEN=your_bot_token_here
DATABASE_PATH=./data/bugs.db
LOG_LEVEL=INFO
```

### Lancer le bot

```bash
python main.py
```

## Commandes du Bot

| Commande | Description |
|----------|-------------|
| `/start` | Démarrer le bot |
| `/new_bug <description>` | Créer un nouveau bug |
| `/list_bugs` | Voir tous les bugs |
| `/bug_details <id>` | Voir les détails d'un bug |
| `/update_status <id> <status>` | Mettre à jour le statut |
| `/close_bug <id>` | Fermer un bug |
| `/help` | Afficher l'aide |

## Structure du Projet

```
MR-SUNG-CHAT-/
├── main.py                 # Point d'entrée du bot
├── requirements.txt        # Dépendances Python
├── .env.example           # Exemple de configuration
├── .gitignore            # Fichiers à ignorer
├── src/
│   ├── __init__.py
│   ├── bot.py            # Logique principale du bot
│   ├── handlers.py       # Gestionnaires de commandes
│   ├── database.py       # Gestion de la base de données
│   ├── models.py         # Modèles de données
│   └── utils.py          # Fonctions utilitaires
├── data/                 # Dossier pour la base de données
└── logs/                 # Dossier pour les logs
```

## Développement

```bash
# Installer en mode développement
pip install -r requirements-dev.txt

# Lancer les tests
pytest tests/

# Vérifier le style de code
flake8 src/
```

## License

MIT