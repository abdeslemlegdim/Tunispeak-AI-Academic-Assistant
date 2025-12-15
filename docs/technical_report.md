# TuniSpeak - Rapport Technique

## Résumé Exécutif

TuniSpeak est un système de questions-réponses trilingue (Français, Arabe, Darija tunisienne) conçu pour les services étudiants. Le système utilise une architecture de Retrieval-Augmented Generation (RAG) de niveau Silver, combinant recherche sparse (BM25) et dense (embeddings) avec re-ranking pour fournir des réponses précises avec attribution des sources.

**Niveau atteint**: Silver (avec bases pour Gold/Platinum)

## 1. Introduction

### 1.1 Contexte
Les étudiants et le personnel administratif ont besoin d'accéder rapidement à l'information sur les procédures et règlements institutionnels. Le défi est amplifié par le contexte multilingue tunisien où coexistent le français, l'arabe standard et la darija tunisienne.

### 1.2 Objectifs
- Système Q/R fiable basé sur documents officiels
- Support trilingue avec détection automatique
- Attribution des sources pour transparence
- Performance temps réel (< 2s)
- Architecture extensible vers Gold/Platinum

## 2. Architecture Système

### 2.1 Vue d'ensemble

```
┌─────────────┐
│   Documents │
│  (PDF/Word) │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│   Ingestion &   │
│   Chunking      │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐     ┌──────────────┐
│  Hybrid Index   │────▶│  BM25 Index  │
│                 │     └──────────────┘
│                 │     ┌──────────────┐
│                 │────▶│ FAISS Index  │
└──────┬──────────┘     └──────────────┘
       │
       ▼
┌─────────────────┐
│   Retrieval +   │
│   Re-ranking    │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│  QA Generation  │
│  + Attribution  │
└──────┬──────────┘
       │
       ▼
┌─────────────────┐
│   Response      │
└─────────────────┘
```

### 2.2 Composants Principaux

#### 2.2.1 Ingestion de Documents
- **Formats supportés**: PDF, DOCX, TXT
- **OCR**: pytesseract pour documents scannés
- **Chunking**: 512 caractères avec overlap de 50
- **Métadonnées**: source, filename, page, chunk_id

#### 2.2.2 Système de Retrieval (Silver)

**Sparse Retrieval - BM25**
- Algorithme: Okapi BM25
- Tokenisation: simple split (améliorable avec spaCy)
- Avantage: efficace pour matching exact de termes

**Dense Retrieval - Embeddings**
- Modèle: `paraphrase-multilingual-mpnet-base-v2`
- Dimensions: 768
- Index: FAISS avec Inner Product (cosine similarity)
- Normalisation L2 pour embeddings

**Hybrid Scoring**
- Combinaison pondérée: 30% BM25 + 70% Dense
- Normalisation des scores avant fusion
- Top-K: 10 candidats avant re-ranking

**Re-ranking**
- Modèle: Cross-encoder `ms-marco-MiniLM-L-12-v2`
- Input: paires (query, document)
- Output: scores de pertinence précis
- Top-K final: 3 documents

#### 2.2.3 Génération de Réponses

**Configuration LLM**
- Modèle primaire: GPT-3.5-turbo (optionnel)
- Fallback: QA extractif du top document
- Température: 0.3 (déterministe)
- Max tokens: 500

**Prompting**
- Instructions multilingues selon langue détectée
- Contexte avec sources numérotées
- Garde-fous: répondre UNIQUEMENT depuis documents
- Attribution forcée avec [Source X]

**Garde-fous**
- Abstention si confiance < 0.3
- Validation de présence de sources
- Limite de longueur de réponse
- Détection de hallucinations (basique)

#### 2.2.4 Détection de Langue

**Méthodes**
1. Détection de base: langdetect
2. Patterns Darija: regex pour mots-clés spécifiques
3. Script mixing: détection Latin + Arabe

**Normalisation**
- Darija: mapping de variantes courantes
- Arabe: normalisation hamza et ta marbuta
- Whitespace cleanup

## 3. API et Interface

### 3.1 Architecture API
- Framework: FastAPI
- CORS: activé pour développement
- Documentation: OpenAPI (Swagger)

### 3.2 Endpoints
- `GET /health`: Status système
- `POST /ask`: Poser question
- `POST /index`: Indexer documents
- `POST /upload`: Upload document
- `GET /documents`: Lister documents

### 3.3 Interface Web
- Technologies: HTML5, CSS3, JavaScript vanilla
- Features:
  - Sélecteur de langue
  - Chat interface
  - Affichage sources
  - Score de confiance
  - Temps de réponse

## 4. Évaluation

### 4.1 Métriques Implémentées

**QA Metrics**
- Exact Match (EM)
- F1 Score (token-level)

**Retrieval Metrics**
- Recall@k (k=1,3,5,10)
- Precision@k
- MRR (Mean Reciprocal Rank)
- nDCG (via scikit-learn)

**Calibration Metrics**
- Brier Score
- Expected Calibration Error (ECE)

**Performance Metrics**
- Latence moyenne, médiane, P95, P99
- Throughput (req/s)

### 4.2 Objectifs Silver

| Métrique | Objectif | Méthode |
|----------|----------|---------|
| Recall@5 | > 0.85 | Evaluation sur test set |
| F1 Score | > 0.70 | Token-level comparison |
| Latence | < 2000ms | P95 measurement |
| Attribution | > 0.90 | Source citation rate |
| Brier | < 0.20 | Confidence calibration |

## 5. Données

### 5.1 Corpus
- Documents institutionnels (PDF/Word)
- FAQ annotée (1000-3000 paires)
- Métadonnées de sources

### 5.2 Prétraitement
- Nettoyage texte
- Segmentation en chunks
- Extraction métadonnées
- Normalisation encodage (UTF-8)

### 5.3 Considérations Éthiques
- Confidentialité documents internes
- Contrôle d'accès (à implémenter)
- Biais linguistiques (tests par sous-groupes)
- Red-teaming pour robustesse

## 6. Comparaison des Niveaux

### Bronze (Baseline)
- ✅ TF-IDF retrieval
- ✅ QA extractif simple
- ✅ End-to-end fonctionnel

### Silver (Implémenté)
- ✅ Dense retrieval + BM25
- ✅ Re-ranking cross-encoder
- ✅ Prompting contrôlé
- ✅ Garde-fous basiques
- ✅ Détection langue + normalisation
- ✅ Attribution sources
- ✅ API + UI web

### Gold (Prochaine étape)
- ⬜ Fine-tuning encodeur multilingue
- ⬜ Domain adaptation sur corpus
- ⬜ Meilleure normalisation Darija
- ⬜ Query expansion
- ⬜ Active learning

### Platinum (Vision)
- ⬜ Knowledge distillation
- ⬜ Petit modèle optimisé
- ⬜ Calibration avancée
- ⬜ Uncertainty quantification
- ⬜ Abstention intelligente
- ⬜ Feedback loop automatisé

## 7. Déploiement

### 7.1 Prérequis
- Python 3.8+
- 8GB RAM minimum (16GB recommandé)
- GPU optionnel (améliore vitesse encoding)

### 7.2 Installation
```bash
git clone [repo]
cd TuniSpeak
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 7.3 Configuration
- Variables d'environnement (.env)
- Chemins des données
- Clé API OpenAI (optionnel)

### 7.4 Exécution
```bash
# Indexer documents
python scripts/index_documents.py

# Lancer API
uvicorn src.api.main:app --host 0.0.0.0 --port 8000

# Accéder UI: http://localhost:8000
```

## 8. Tests

### 8.1 Tests Unitaires
- Ingestion: chunking, cleaning
- Language: détection, normalisation
- Evaluation: métriques QA et retrieval

### 8.2 Tests d'Intégration
- Pipeline complet
- API endpoints
- Upload et indexation

### 8.3 Tests de Performance
- Benchmarking latence
- Load testing
- Memory profiling

## 9. Limitations Actuelles

### 9.1 Techniques
- Darija: détection basée sur patterns simples
- Pas de fine-tuning modèles
- Pas de conversation multi-tours
- Scalabilité limitée (FAISS in-memory)

### 9.2 Données
- Corpus limité aux documents fournis
- Pas de mise à jour temps réel
- Qualité OCR variable

### 9.3 Linguistiques
- Darija: pas d'orthographe standardisée
- Code-switching peut confondre détecteur
- Dialectes régionaux non gérés

## 10. Améliorations Futures

### 10.1 Court terme
1. Fine-tuning sur données domaine
2. Amélioration normalisation Darija
3. Meilleure gestion erreurs OCR
4. Logging et monitoring avancés
5. Tests de charge et optimisation

### 10.2 Moyen terme (Gold)
1. Encodeur multilingue fine-tuné
2. Query expansion
3. Document ranking avancé
4. Feedback utilisateur intégré
5. A/B testing framework

### 10.3 Long terme (Platinum)
1. Modèle distillé optimisé
2. Edge deployment
3. Offline capability
4. Multi-modal (images dans docs)
5. Conversation contextuelle

## 11. Conclusion

TuniSpeak niveau Silver offre une base solide pour un système Q/R trilingue avec:
- Architecture RAG hybride performante
- Support FR/AR/Darija avec détection auto
- Attribution sources transparente
- API complète et UI fonctionnelle
- Framework d'évaluation complet

Le système est prêt pour déploiement pilote et évolution vers Gold/Platinum avec fine-tuning et optimisations avancées.

## 12. Références

1. Lewis et al. (2020) - "Retrieval-Augmented Generation"
2. Robertson & Zaragoza (2009) - "The Probabilistic Relevance Framework: BM25"
3. Reimers & Gurevych (2019) - "Sentence-BERT"
4. Guo et al. (2017) - "On Calibration of Modern Neural Networks"
5. FAISS Documentation - Facebook AI Research
6. LangChain Documentation
7. FastAPI Documentation

---

**Date**: Novembre 2025  
**Version**: 0.1.0  
**Statut**: Silver Level - Production Ready
