# TuniSpeak - Guide de Démarrage Rapide

## Installation

### 1. Cloner ou télécharger le projet

```powershell
cd C:\
# Le projet est déjà dans C:\TuniSpeak
```

### 2. Créer un environnement virtuel

```powershell
cd C:\TuniSpeak
python -m venv venv
.\venv\Scripts\activate
```

### 3. Installer les dépendances

```powershell
pip install -r requirements.txt
```

### 4. Configuration

Copier le fichier de configuration exemple:
```powershell
copy .env.example .env
```

Éditer `.env` et configurer:
- `OPENAI_API_KEY` (optionnel, pour utiliser GPT)
- Autres paramètres selon vos besoins

## Utilisation

### Étape 1: Préparer les documents

Placer vos documents (PDF, Word, TXT) dans le dossier `data/documents/`:

```powershell
mkdir data\documents
# Copier vos fichiers dans ce dossier
```

### Étape 2: Indexer les documents

```powershell
python scripts\index_documents.py --input data\documents --output data\index
```

### Étape 3: Lancer l'API

```powershell
python -m uvicorn src.api.main:app --reload --port 8000
```

### Étape 4: Accéder à l'interface

Ouvrir votre navigateur: `http://localhost:8000`

## Test du système

### Tester avec des questions exemple

```powershell
python scripts\test_qa.py
```

### Évaluation sur un ensemble de test

Créer un fichier `test_set.json`:
```json
[
  {
    "question": "Comment m'inscrire?",
    "answer": "Pour vous inscrire..."
  }
]
```

Lancer l'évaluation:
```powershell
python scripts\evaluate.py --test-file test_set.json
```

## Endpoints API

### GET /health
Vérifier l'état du système

### POST /ask
Poser une question
```json
{
  "question": "Comment m'inscrire?",
  "language": "fr",
  "top_k": 3
}
```

### POST /index
Indexer des documents
```json
{
  "documents_path": "./data/documents"
}
```

### POST /upload
Uploader un document

### GET /documents
Lister les documents indexés

## Documentation API

Une fois l'API lancée, accéder à:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Structure des réponses

Les réponses incluent:
- **answer**: La réponse générée
- **sources**: Liste des sources citées
- **confidence**: Score de confiance (0-1)
- **language**: Langue détectée/utilisée
- **processing_time_ms**: Temps de traitement

## Dépannage

### Problème: Index non trouvé
**Solution**: Exécuter `python scripts\index_documents.py`

### Problème: Pas de documents trouvés
**Solution**: Vérifier que les fichiers sont dans `data/documents`

### Problème: Erreur OpenAI
**Solution**: 
- Vérifier la clé API dans `.env`
- Le système fonctionne aussi sans OpenAI (mode fallback)

### Problème: Erreur d'encodage
**Solution**: Assurer que les fichiers sont en UTF-8

## Support multilingue

Le système détecte automatiquement la langue:
- **Français**: Texte standard
- **Arabe**: Script arabe (RTL)
- **Darija**: Détection par patterns (latin ou arabe)

Vous pouvez forcer la langue avec le paramètre `language`.

## Prochaines étapes

1. Ajouter vos documents institutionnels
2. Tester avec des questions réelles
3. Collecter les retours utilisateurs
4. Affiner les paramètres (chunk_size, top_k, etc.)
5. Monitorer les performances

Pour plus d'informations, consulter:
- [README.md](../README.md)
- [Model Card](model_card.md)
- [Data Card](data_card.md)
