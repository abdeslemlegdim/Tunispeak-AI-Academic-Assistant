# TuniSpeak - Démarrage Rapide (Windows)

## Installation Rapide

### Étape 1 : Installation
Double-cliquez sur `install.bat` ou exécutez dans PowerShell :
```powershell
.\install.bat
```

### Étape 2 : Configuration (Optionnel)
Si vous avez une clé OpenAI :
```powershell
copy .env.example .env
notepad .env
# Ajoutez votre OPENAI_API_KEY
```

### Étape 3 : Indexer les documents
Double-cliquez sur `index_docs.bat` ou :
```powershell
.\index_docs.bat
```

### Étape 4 : Lancer le serveur
Double-cliquez sur `start_server.bat` ou :
```powershell
.\start_server.bat
```

### Étape 5 : Utiliser l'application
Ouvrez votre navigateur : **http://localhost:8000**

## Scripts Disponibles

- **install.bat** : Installe toutes les dépendances
- **start_server.bat** : Lance le serveur web
- **index_docs.bat** : Indexe les documents dans data/documents

## Ajouter Vos Documents

1. Placez vos fichiers PDF, Word ou TXT dans `data\documents\`
2. Exécutez `index_docs.bat`
3. Relancez le serveur si nécessaire

## Dépannage

### Erreur "Python est introuvable"
Installez Python depuis https://www.python.org/ ou le Microsoft Store

### Erreur de port 8000 déjà utilisé
Changez le port dans start_server.bat :
```
py -m uvicorn src.api.main:app --reload --port 8001
```

### Le système n'est pas indexé
Exécutez `index_docs.bat` pour indexer les documents

## Documentation Complète

Voir `docs\` pour :
- `quickstart.md` - Guide détaillé
- `api.md` - Documentation API
- `model_card.md` - Détails du modèle
- `technical_report.md` - Rapport technique

## Support

Pour toute question, consultez la documentation dans le dossier `docs\`
