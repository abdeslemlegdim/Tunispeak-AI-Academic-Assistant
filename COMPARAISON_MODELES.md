# 🎯 Comparaison des Modèles - Guide Rapide

## 🚀 Utilisation Simple

### Option 1: Menu Interactif (Recommandé)
```bash
choose_model.bat
```
1. Choisir un modèle (1-5)
2. Entrer votre question
3. Comparer avec un autre modèle

### Option 2: Test Rapide
```bash
test_model.bat gpt-3.5-turbo "Comment s'inscrire?"
test_model.bat gpt-4 "Comment s'inscrire?"
```

### Option 3: Comparaison Automatique
```bash
compare_models.bat
```
Compare TOUS les modèles avec la même question.

## 📊 Questions de Test Recommandées

### Simple
```
Quels sont les horaires d'ESPRIT?
```

### Complexe
```
Explique-moi le processus complet d'inscription à ESPRIT avec tous les documents nécessaires
```

### Multilingue
```
كيف يمكنني التسجيل في المدرسة؟
```

### Hors contexte (test guardrails)
```
Comment faire un gâteau?
```

## 📖 Documentation Complète

- `docs/GUIDE_COMPARAISON_MODELES.md` - Guide détaillé
- `docs/DEMO_COMPARAISON.md` - Scénario de présentation

## ⚠️ Prérequis

1. Clé API OpenAI configurée dans `.env`:
   ```
   OPENAI_API_KEY=sk-votre-clé-ici
   ```

2. Environnement virtuel activé et modules installés

3. Index de documents chargé (dans `./data/index`)

## 💡 Astuce

Pour la démo au professeur, utilisez `choose_model.bat` - c'est le plus visuel et interactif !
