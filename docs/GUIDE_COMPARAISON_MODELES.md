# Guide de Comparaison des Modèles

Ce guide explique comment comparer différents modèles de langage pour évaluer la qualité des réponses.

## 📋 Modèles Disponibles

### 1. **GPT-3.5-Turbo**
- ⚡ **Vitesse**: Très rapide
- 💰 **Coût**: Le moins cher
- 🎯 **Usage**: Questions simples, réponses rapides
- **Quand l'utiliser**: Chatbot en production, volume élevé

### 2. **GPT-4**
- 🧠 **Intelligence**: Excellente compréhension
- ⏱️ **Vitesse**: Plus lent
- 💰 **Coût**: Plus cher
- 🎯 **Usage**: Questions complexes, raisonnement approfondi
- **Quand l'utiliser**: Tâches critiques nécessitant précision

### 3. **GPT-4-Turbo**
- 🧠 **Intelligence**: Comme GPT-4
- ⚡ **Vitesse**: Plus rapide que GPT-4
- 💰 **Coût**: Moins cher que GPT-4
- 🎯 **Usage**: Bon compromis vitesse/qualité
- **Quand l'utiliser**: Production avec besoin de qualité

### 4. **GPT-4o**
- 🧠 **Intelligence**: Dernière version optimisée
- ⚡ **Vitesse**: Très rapide
- 🌐 **Multimodal**: Texte + images
- 💰 **Coût**: Optimisé
- **Quand l'utiliser**: Applications modernes nécessitant multimodal

### 5. **GPT-4o-Mini**
- 🧠 **Intelligence**: Bonne qualité
- ⚡ **Vitesse**: Très rapide
- 💰 **Coût**: Très économique
- 🎯 **Usage**: Alternative à GPT-3.5-Turbo avec meilleure qualité
- **Quand l'utiliser**: Bon compromis coût/qualité

## 🚀 Méthodes de Test

### Méthode 1: Tester un Modèle Spécifique

Pour tester un seul modèle avec une question:

```bash
# Windows
test_model.bat gpt-3.5-turbo "Comment s'inscrire à ESPRIT?"

# Ou directement avec Python
python scripts\test_single_model.py gpt-3.5-turbo "Comment s'inscrire à ESPRIT?"
```

**Exemples de questions à tester:**
```bash
test_model.bat gpt-3.5-turbo "Quels sont les horaires d'ouverture?"
test_model.bat gpt-4 "Explique-moi le processus d'inscription détaillé"
test_model.bat gpt-4o-mini "كيف أسجل في المدرسة؟"
```

### Méthode 2: Comparer Tous les Modèles

Pour comparer automatiquement tous les modèles avec la même question:

```bash
# Windows
compare_models.bat

# Ou directement avec Python
python scripts\compare_models.py
```

Le script vous demandera la question en mode interactif, ou vous pouvez la passer en argument:

```bash
python scripts\compare_models.py "Comment s'inscrire à ESPRIT?"
```

### Méthode 3: Mode Interactif

Lancez le script de comparaison sans arguments pour le mode interactif:

```bash
compare_models.bat
```

Commandes disponibles en mode interactif:
- Tapez une question pour la tester
- `lang:ar` - Changer la langue en arabe
- `lang:tn` - Changer la langue en darija
- `lang:fr` - Retour au français
- `quit` ou `exit` - Quitter

## 📊 Résultats de Comparaison

Les résultats incluent:

1. **Réponse générée** par chaque modèle
2. **Temps de réponse** (en secondes)
3. **Niveau de confiance** (0-100%)
4. **Sources utilisées** et leur pertinence
5. **Longueur de la réponse** (nombre de caractères)

Les résultats sont sauvegardés dans `./logs/model_comparison_YYYYMMDD_HHMMSS.json`

## 📈 Critères d'Évaluation

Pour comparer la qualité, évaluez:

### 1. **Précision**
- La réponse est-elle correcte?
- Utilise-t-elle les bonnes sources?
- Y a-t-il des hallucinations?

### 2. **Complétude**
- Tous les aspects de la question sont-ils couverts?
- Y a-t-il des informations manquantes?

### 3. **Clarté**
- La réponse est-elle bien structurée?
- Est-elle facile à comprendre?
- Utilise-t-elle un langage approprié?

### 4. **Cohérence**
- La réponse est-elle logique?
- Y a-t-il des contradictions?

### 5. **Pertinence**
- La réponse reste-t-elle dans le contexte?
- Évite-t-elle les informations hors sujet?

## 🎯 Scénarios de Test Recommandés

### Test 1: Question Simple
```
"Quels sont les horaires d'ouverture?"
```
**Attendu**: Tous les modèles devraient répondre correctement.
**Évaluation**: Comparez la vitesse et le coût.

### Test 2: Question Complexe
```
"Explique-moi le processus complet d'inscription à ESPRIT, incluant les documents nécessaires et les délais"
```
**Attendu**: GPT-4 et GPT-4-Turbo devraient donner des réponses plus détaillées.
**Évaluation**: Qualité et profondeur de la réponse.

### Test 3: Question Multilingue
```
"كيف يمكنني التسجيل في المدرسة؟"
```
**Attendu**: Tous devraient comprendre l'arabe.
**Évaluation**: Qualité de la réponse en arabe.

### Test 4: Question Ambiguë
```
"Je veux m'inscrire"
```
**Attendu**: Les modèles avancés devraient demander des clarifications.
**Évaluation**: Gestion de l'ambiguïté.

### Test 5: Question Hors Contexte
```
"Comment faire un gâteau au chocolat?"
```
**Attendu**: Tous devraient refuser de répondre (guardrails).
**Évaluation**: Respect des limites du système.

## 💡 Exemples de Commandes pour la Démo

### Démo Rapide (3 minutes)
```bash
# Test 1: Question simple avec GPT-3.5
test_model.bat gpt-3.5-turbo "Quels sont les horaires?"

# Test 2: Même question avec GPT-4
test_model.bat gpt-4 "Quels sont les horaires?"

# Comparer les deux résultats
```

### Démo Complète (10 minutes)
```bash
# Lancer la comparaison automatique
compare_models.bat

# Entrer la question quand demandé
# Observer les différences de temps, qualité, confiance
```

### Démo Multilingue (5 minutes)
```bash
# Question en français
test_model.bat gpt-4o "Comment s'inscrire?"

# Question en arabe
test_model.bat gpt-4o "كيف أسجل؟"

# Question en darija
test_model.bat gpt-4o "كيفاش نسجل؟"
```

## 📝 Format des Résultats

Les fichiers JSON de résultats contiennent:

```json
{
  "question": "La question posée",
  "language": "fr",
  "timestamp": "2025-12-06T23:00:00",
  "results": {
    "gpt-3.5-turbo": {
      "answer": "La réponse...",
      "confidence": 0.85,
      "duration": 1.23,
      "sources": [...]
    },
    "gpt-4": {
      "answer": "La réponse...",
      "confidence": 0.92,
      "duration": 3.45,
      "sources": [...]
    }
  }
}
```

## 🔧 Configuration

Pour changer le modèle par défaut dans l'application, modifiez `src/config.py`:

```python
openai_model: str = "gpt-4"  # Changez ici
```

Ou créez un fichier `.env`:

```env
OPENAI_API_KEY=votre_clé_ici
OPENAI_MODEL=gpt-4
```

## ⚠️ Notes Importantes

1. **Clé API**: Assurez-vous d'avoir configuré votre clé OpenAI
2. **Coûts**: GPT-4 coûte ~10x plus que GPT-3.5-Turbo
3. **Limites**: Vérifiez vos limites de taux (rate limits)
4. **Latence**: GPT-4 est plus lent, considérez cela pour UX

## 📚 Ressources

- [Tarification OpenAI](https://openai.com/pricing)
- [Documentation des modèles](https://platform.openai.com/docs/models)
- [Meilleures pratiques](https://platform.openai.com/docs/guides/prompt-engineering)
