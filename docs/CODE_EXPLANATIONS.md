# EXPLICATIONS DÉTAILLÉES DU CODE - TuniSpeak

## 📁 STRUCTURE DU PROJET

```
TuniSpeak/
├── src/
│   ├── retrieval/          # Système de recherche
│   │   └── hybrid_retriever.py   ← CŒUR DU SYSTÈME
│   ├── qa/                 # Génération de réponses
│   │   └── qa_system.py
│   ├── language/           # Détection de langue
│   │   └── detector.py
│   ├── ingestion/          # Traitement de documents
│   │   └── document_processor.py
│   ├── api/                # Interface REST
│   │   └── main.py
│   └── config.py           # Configuration
├── data/
│   ├── documents/          # Documents sources
│   └── index/              # Index créés
└── scripts/
    └── index_documents.py  # Script d'indexation
```

---

## 1️⃣ HYBRID RETRIEVER (hybrid_retriever.py)

### 🔍 Vue d'ensemble

Le HybridRetriever combine 3 techniques de recherche :
1. **BM25** (sparse, basé sur mots-clés) - 30%
2. **Dense Embeddings** (sémantique) - 70%
3. **Re-ranking** (Cross-Encoder) - affinage final

### 📝 Code expliqué ligne par ligne

#### A. INITIALISATION (`__init__`)

```python
def __init__(
    self,
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2",
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-12-v2",
    use_reranker: bool = True
):
```

**Que fait ce code ?**
- Charge le modèle d'embeddings multilingue (768 dimensions)
- Charge le modèle de re-ranking
- Initialise les structures de données vides

**Pourquoi ce modèle ?**
- `paraphrase-multilingual-mpnet-base-v2` : 
  - Support FR/AR/50+ langues
  - 768 dimensions (bon compromis vitesse/précision)
  - Entraîné sur 1 milliard de paires de phrases

```python
self.embedding_model = SentenceTransformer(embedding_model)
```
↑ Charge le modèle en mémoire (~400MB)

```python
self.reranker = CrossEncoder(reranker_model)
```
↑ Charge le re-ranker (~130MB)

**Variables d'état :**
```python
self.bm25 = None              # Index BM25 (vide au début)
self.faiss_index = None       # Index FAISS (vide au début)
self.documents = []           # Liste des documents originaux
self.tokenized_docs = []      # Documents tokenisés pour BM25
```

---

#### B. INDEXATION (`index_documents`)

```python
def index_documents(self, documents: List[Dict[str, Any]]):
```

**Input :** Liste de dictionnaires
```python
[
  {
    "text": "La note minimale est 10/20...",
    "metadata": {
      "source": "reglement.txt",
      "chunk_id": 5,
      "page": 2
    }
  },
  ...
]
```

**Étape 1 : Extraction des textes**
```python
texts = [doc["text"] for doc in documents]
# Exemple : ["La note minimale...", "Pour obtenir une attestation..."]
```

**Étape 2 : Indexation BM25 (Sparse)**
```python
self.tokenized_docs = [text.lower().split() for text in texts]
# ["la", "note", "minimale", "est", "10/20", ...]
```

↓ Pourquoi `.lower().split()` ?
- `lower()` : normalisation (Note = note)
- `split()` : découpage en mots

```python
self.bm25 = BM25Okapi(self.tokenized_docs)
```

**BM25 = Formule mathématique :**
```
score(D,Q) = Σ IDF(qi) × (f(qi,D) × (k1+1)) / (f(qi,D) + k1×(1-b+b×|D|/avgdl))

Où :
- D = Document
- Q = Query (question)
- qi = mot de la query
- f(qi,D) = fréquence du mot dans D
- IDF = Inverse Document Frequency
- k1, b = paramètres (1.5, 0.75 par défaut)
- |D| = longueur du document
- avgdl = longueur moyenne des documents
```

**Étape 3 : Indexation Dense (Semantic)**
```python
embeddings = self.embedding_model.encode(
    texts,
    show_progress_bar=True,
    convert_to_numpy=True
)
```

**Que fait `encode()` ?**
1. Tokenisation : "La note minimale" → [245, 1043, 3421, ...]
2. Passage dans le réseau de neurones (12 couches Transformer)
3. Output : vecteur de 768 dimensions

**Exemple visuel :**
```
Texte : "Comment obtenir une attestation ?"
    ↓ Tokenisation
Tokens : [142, 5621, 892, 7534, ...]
    ↓ Transformer (12 couches)
Embedding : [0.23, -0.15, 0.67, ..., 0.42]  ← 768 valeurs
```

**Pourquoi 768 dimensions ?**
- Chaque dimension capture un aspect sémantique différent
- Dimension 0 : "formalité administrative"
- Dimension 1 : "demande étudiant"
- ...
- Dimension 767 : "urgence"

**Étape 4 : Création index FAISS**
```python
dimension = embeddings.shape[1]  # 768
self.faiss_index = faiss.IndexFlatIP(dimension)
```

`IndexFlatIP` = Index Flat Inner Product
- Flat : recherche exacte (pas d'approximation)
- IP : Inner Product = similarité cosinus

```python
faiss.normalize_L2(embeddings)
```
↑ Normalisation pour que tous les vecteurs aient norme = 1

**Pourquoi normaliser ?**
```
Sans normalisation :
  vec1 = [1, 2, 3] (norme = 3.74)
  vec2 = [10, 20, 30] (norme = 37.4)
  → vec2 toujours score plus élevé !

Avec normalisation :
  vec1 = [0.27, 0.53, 0.80] (norme = 1)
  vec2 = [0.27, 0.53, 0.80] (norme = 1)
  → Comparaison juste !
```

```python
self.faiss_index.add(embeddings)
```
↑ Ajoute tous les vecteurs à l'index (59 vecteurs dans notre cas)

---

#### C. RECHERCHE BM25 (`retrieve_bm25`)

```python
def retrieve_bm25(self, query: str, top_k: int = 10):
```

**Exemple concret :**
```python
query = "comment obtenir attestation inscription"

# Étape 1 : Tokenisation
tokenized_query = query.lower().split()
# ["comment", "obtenir", "attestation", "inscription"]

# Étape 2 : Calcul des scores BM25
scores = self.bm25.get_scores(tokenized_query)
# [0.0, 5.2, 0.3, 8.7, 2.1, ...]  ← score pour chaque document
#   ↑    ↑    ↑    ↑
#  doc0 doc1 doc2 doc3

# Étape 3 : Tri décroissant
top_indices = np.argsort(scores)[::-1][:top_k]
# [3, 1, 4, ...]  ← indices des 10 meilleurs docs
```

**Pourquoi BM25 est efficace ?**
```
Document A : "attestation inscription ESPRIT étudiant"
Document B : "la la la la attestation la la la"

Query : "attestation inscription"

BM25 préfère A car :
- "attestation" ET "inscription" présents
- Termes rares (IDF élevé)
- Document court (moins de dilution)
```

---

#### D. RECHERCHE DENSE (`retrieve_dense`)

```python
def retrieve_dense(self, query: str, top_k: int = 10):
```

**Processus :**

```python
# Étape 1 : Encoder la query
query_embedding = self.embedding_model.encode([query])
# "comment obtenir attestation" → [0.12, -0.34, 0.78, ...]

# Étape 2 : Normaliser
faiss.normalize_L2(query_embedding)

# Étape 3 : Recherche par similarité
scores, indices = self.faiss_index.search(query_embedding, top_k)
```

**Comment FAISS trouve les similarités ?**
```
Query vector : Q = [0.2, 0.5, -0.3, ...]

Documents vectors :
D1 = [0.1, 0.6, -0.2, ...]
D2 = [0.9, 0.1,  0.8, ...]
D3 = [0.2, 0.5, -0.3, ...]  ← Très similaire à Q !

Similarité cosinus = Q · D / (||Q|| × ||D||)

Q · D1 = 0.2×0.1 + 0.5×0.6 + (-0.3)×(-0.2) = 0.38
Q · D2 = 0.2×0.9 + 0.5×0.1 + (-0.3)×0.8 = 0.01
Q · D3 = 0.2×0.2 + 0.5×0.5 + (-0.3)×(-0.3) = 0.38

→ D1 et D3 sont les plus similaires !
```

**Avantage de Dense vs BM25 :**
```
Query : "procédure pour obtenir certificat"
Document : "comment demander une attestation"

BM25 : Score faible (mots différents)
Dense : Score élevé (sens identique !)
  - "procédure" ≈ "comment"
  - "obtenir" ≈ "demander"
  - "certificat" ≈ "attestation"
```

---

#### E. RE-RANKING (`rerank`)

```python
def rerank(self, query: str, candidates: List[Dict], top_k: int = 3):
```

**Pourquoi re-ranker ?**
```
Après BM25+Dense :
1. Doc A : score 0.75 (pertinent mais mal classé)
2. Doc B : score 0.74 (peu pertinent mais bon score)
3. Doc C : score 0.73 (très pertinent mais mal classé)

Après Re-ranking :
1. Doc C : score 0.95 ✓ (très pertinent maintenant #1)
2. Doc A : score 0.88 ✓
3. Doc B : score 0.62
```

**Comment ça marche ?**
```python
# Préparer les paires [query, document]
pairs = [
  ["comment obtenir attestation", "Pour obtenir une attestation..."],
  ["comment obtenir attestation", "La bibliothèque est ouverte..."],
  ...
]

# Le Cross-Encoder évalue chaque paire
scores = self.reranker.predict(pairs)
# [0.95, 0.32, 0.88, ...]
```

**Cross-Encoder vs Bi-Encoder :**
```
Bi-Encoder (ce qu'on utilise pour Dense) :
  Query → Encoder → Vector Q
  Doc   → Encoder → Vector D
  Score = Q · D
  ✓ Rapide : encode une fois, compare millions de fois
  ✗ Moins précis : pas d'interaction directe

Cross-Encoder (re-ranking) :
  [Query + Doc] → Encoder → Score direct
  ✓ Très précis : voit query et doc ensemble
  ✗ Lent : doit encoder chaque paire
  → Utilisé seulement sur top 10 candidats
```

---

#### F. RECHERCHE HYBRIDE (`retrieve`)

```python
def retrieve(
    self,
    query: str,
    top_k: int = 10,
    rerank_top_k: int = 3,
    bm25_weight: float = 0.3,
    dense_weight: float = 0.7
):
```

**Processus complet :**

```python
# ÉTAPE 1 : Recherche BM25
bm25_results = self.retrieve_bm25(query, top_k=10)
# [
#   {"doc": "...", "score": 8.5, "method": "bm25"},
#   {"doc": "...", "score": 6.2, "method": "bm25"},
#   ...
# ]

# ÉTAPE 2 : Recherche Dense
dense_results = self.retrieve_dense(query, top_k=10)
# [
#   {"doc": "...", "score": 0.92, "method": "dense"},
#   {"doc": "...", "score": 0.87, "method": "dense"},
#   ...
# ]

# ÉTAPE 3 : Fusion des scores
```

**Algorithme de fusion :**
```python
doc_scores = {}

# Normaliser BM25 (scores très variables)
max_bm25 = max(r["score"] for r in bm25_results)  # 8.5
for result in bm25_results:
    normalized = result["score"] / max_bm25
    # 8.5/8.5 = 1.0
    # 6.2/8.5 = 0.73
    
    weighted = normalized * 0.3  # poids BM25
    # 1.0 × 0.3 = 0.30
    # 0.73 × 0.3 = 0.22
```

```python
# Ajouter scores Dense
for result in dense_results:
    weighted = result["score"] * 0.7  # poids Dense
    # 0.92 × 0.7 = 0.64
    # 0.87 × 0.7 = 0.61
    
    # Si même document dans BM25 et Dense : additionner
    combined_score = bm25_score + dense_score
```

**Exemple de fusion :**
```
Document X :
  BM25 score normalisé : 0.30 × 0.3 = 0.09
  Dense score          : 0.92 × 0.7 = 0.64
  Score final          : 0.09 + 0.64 = 0.73

Document Y :
  BM25 score normalisé : 0.73 × 0.3 = 0.22
  Dense score          : 0.30 × 0.7 = 0.21
  Score final          : 0.22 + 0.21 = 0.43

→ Document X est meilleur (0.73 > 0.43)
```

**ÉTAPE 4 : Re-ranking final**
```python
final_results = self.rerank(query, combined_results, rerank_top_k=3)
# Garde les 3 meilleurs après affinage
```

---

#### G. SAUVEGARDE/CHARGEMENT (`save_index` / `load_index`)

```python
def save_index(self, path: str):
```

**Fichiers créés :**
```
data/index/
├── bm25.pkl          # Index BM25 (tokenized_docs)
├── faiss.index       # Index FAISS (vecteurs)
└── documents.pkl     # Documents originaux
```

**Pourquoi sauvegarder ?**
- Éviter de réindexer à chaque démarrage (long !)
- Première indexation : ~40 secondes
- Chargement depuis fichier : ~2 secondes

```python
# Sauvegarder BM25
with open(path / "bm25.pkl", "wb") as f:
    pickle.dump({
        "bm25": self.bm25,              # Objet BM25
        "tokenized_docs": self.tokenized_docs  # Mots tokenisés
    }, f)
```

`pickle` = Sérialisation Python (convertit objets → bytes)

```python
# Sauvegarder FAISS
faiss.write_index(self.faiss_index, str(path / "faiss.index"))
```

FAISS a son propre format optimisé pour les vecteurs

---

## 2️⃣ QA SYSTEM (qa_system.py)

### 📖 Lecture du code

<details>
<summary>Cliquez pour voir le code complet</summary>

```python
class QASystem:
    def __init__(self, model: str = "gpt-3.5-turbo", api_key: str = None):
        self.model = model
        self.client = OpenAI(api_key=api_key) if api_key else None
        
    def generate_answer(
        self,
        query: str,
        context: List[Dict],
        language: str = "fr"
    ) -> Dict:
        """
        Génère une réponse basée sur le contexte.
        """
        
        # Construire le prompt avec contexte
        context_text = "\n\n".join([
            f"[Source {i+1}: {doc['document']['metadata']['source']}]\n{doc['document']['text']}"
            for i, doc in enumerate(context)
        ])
        
        prompt = f"""Tu es un assistant pour les services étudiants d'ESPRIT.
Réponds à la question en utilisant UNIQUEMENT le contexte fourni.
Si la réponse n'est pas dans le contexte, dis "Je ne trouve pas cette information dans les documents."

Contexte :
{context_text}

Question : {query}

Réponds en {language}.
"""

        # Appel à OpenAI (ou fallback)
        if self.client:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}]
            )
            answer = response.choices[0].message.content
        else:
            # Mode fallback : extraction directe
            answer = self._fallback_answer(query, context)
        
        return {
            "answer": answer,
            "sources": [doc["document"]["metadata"] for doc in context],
            "confidence": self._calculate_confidence(context)
        }
```
</details>

### 🔍 Explication

**1. Construction du prompt :**
```python
context_text = "\n\n".join([...])
```

**Résultat :**
```
[Source 1: esprit_reglement.txt]
La note minimale de validation est 10/20...

[Source 2: esprit_procedures.txt]
Pour obtenir une attestation, connectez-vous...
```

**2. Prompt engineering :**
```python
prompt = f"""Tu es un assistant pour les services étudiants d'ESPRIT.
Réponds à la question en utilisant UNIQUEMENT le contexte fourni.
```

**Pourquoi "UNIQUEMENT le contexte" ?**
- Sans cette instruction : GPT invente des réponses
- Avec : GPT est forcé d'utiliser nos documents
- = **Guardrail contre hallucinations**

**3. Mode Fallback :**
```python
def _fallback_answer(self, query, context):
    # Si pas d'API OpenAI, retourner texte le plus pertinent
    return context[0]["document"]["text"]
```

Utile pour :
- Tests sans payer l'API
- Démonstration sans clé API
- Fallback si quota dépassé

---

## 3️⃣ LANGUAGE DETECTOR (detector.py)

```python
class LanguageDetector:
    def __init__(self):
        self.darija_patterns = [
            r'\bkifech\b', r'\bchkoun\b', r'\b9adeh\b',
            r'\bwech\b', r'\bnjabed\b', r'\bchnowa\b'
        ]
        
    def detect(self, text: str) -> str:
        """Détecte la langue : fr, ar, ou tn (Darija)"""
        
        # Vérifier Darija d'abord (patterns spécifiques)
        if any(re.search(pattern, text.lower()) for pattern in self.darija_patterns):
            return "tn"
        
        # Vérifier Arabe (caractères arabes)
        if bool(re.search(r'[\u0600-\u06FF]', text)):
            return "ar"
        
        # Par défaut : Français
        return "fr"
```

**Explication :**

```
Texte : "kifech njabed attestation?"
    ↓
Regex : r'\bkifech\b' match ✓
    ↓
Langue détectée : tn (Darija)

Texte : "كيف أحصل على شهادة؟"
    ↓
Regex : [\u0600-\u06FF] match ✓ (caractères arabes)
    ↓
Langue détectée : ar (Arabe)

Texte : "Comment obtenir attestation ?"
    ↓
Aucun pattern ✗
    ↓
Langue détectée : fr (par défaut)
```

**Unicode ranges :**
```
\u0600-\u06FF = Arabic (600-6FF en hexadécimal)
  0600 = ؀ (début bloc arabe)
  06FF = ۿ (fin bloc arabe)
  Inclut : ا ب ت ث ج ح خ د ذ ر ...
```

---

## 4️⃣ API ENDPOINT (/ask)

```python
@app.post("/ask")
async def ask_question(request: QuestionRequest):
    """Endpoint principal pour poser une question"""
    
    # 1. Détection de langue
    detected_lang = language_detector.detect(request.question)
    language = request.language or detected_lang
    
    # 2. Recherche hybride
    retrieved_docs = retriever.retrieve(
        query=request.question,
        top_k=10,
        rerank_top_k=3
    )
    
    # 3. Génération de réponse
    result = qa_system.generate_answer(
        query=request.question,
        context=retrieved_docs,
        language=language
    )
    
    # 4. Retour JSON
    return {
        "question": request.question,
        "answer": result["answer"],
        "language": language,
        "sources": result["sources"],
        "confidence": result["confidence"]
    }
```

**Flow complet :**
```
Requête HTTP POST /ask
{ "question": "kifech njabed attestation?" }
    ↓
1. Détection langue → "tn" (Darija)
    ↓
2. HybridRetriever.retrieve()
   ├─ BM25 → 10 candidats
   ├─ Dense → 10 candidats
   ├─ Fusion → 10 meilleurs combinés
   └─ Re-rank → 3 finaux
    ↓
3. QASystem.generate_answer()
   ├─ Construction prompt avec contexte
   ├─ Appel OpenAI (ou fallback)
   └─ Génération réponse en Darija
    ↓
4. Retour JSON
{
  "answer": "Bech tjabed attestation...",
  "sources": ["reglement.txt", "procedures.txt"],
  "confidence": 0.94
}
```

---

## 5️⃣ INDEXATION (index_documents.py)

```python
def main():
    # 1. Charger les documents
    processor = DocumentIngestion(chunk_size=512, overlap=50)
    documents = processor.process_directory("./data/documents")
    
    # 2. Créer les chunks
    all_chunks = []
    for doc in documents:
        all_chunks.extend(doc["chunks"])
    
    # 3. Initialiser retriever
    retriever = HybridRetriever()
    
    # 4. Indexer
    retriever.index_documents(all_chunks)
    
    # 5. Sauvegarder
    retriever.save_index("./data/index")
```

**Processus :**
```
Fichier : esprit_reglement.txt (3811 caractères)
    ↓
Lecture du fichier
    ↓
Découpage en chunks (512 car, overlap 50)
    ↓
Chunk 1 : [0:512]     "RÈGLEMENT INTÉRIEUR..."
Chunk 2 : [462:974]   "...ANNÉE ACADÉMIQUE..."  (overlap 50)
Chunk 3 : [924:1436]  "...SYSTÈME DE NOTATION..."
...
Chunk 11 : [3349:3811] "...CONTACTS UTILES"
    ↓
11 chunks avec métadonnées
    ↓
Indexation BM25 + Dense + FAISS
    ↓
Sauvegarde dans data/index/
```

---

## 🎯 RÉSUMÉ DES ALGORITHMES CLÉS

### 1. BM25 (Okapi)
```
Score = IDF × TF normalisé par longueur document
Bon pour : mots-clés exacts, noms propres, acronymes
```

### 2. Dense Embeddings (Sentence-BERT)
```
Texte → Transformer (12 couches) → Vecteur 768D
Similarité = cosinus entre vecteurs
Bon pour : compréhension sémantique, synonymes
```

### 3. FAISS (Facebook AI Similarity Search)
```
Index : 59 vecteurs × 768 dimensions
Recherche : similarité cosinus (Inner Product)
Complexité : O(n) pour IndexFlat, O(log n) pour IVF
```

### 4. Cross-Encoder Re-ranking
```
[Query + Doc] → BERT → Score direct
Plus lent mais plus précis que Bi-Encoder
Utilisé seulement sur top-K candidats
```

### 5. Hybrid Fusion
```
Score_final = α × Score_BM25_norm + β × Score_Dense
α = 0.3 (sparse weight)
β = 0.7 (dense weight)
```

---

## 📊 COMPLEXITÉ ALGORITHMIQUE

| Opération | Complexité Temps | Complexité Espace |
|-----------|------------------|-------------------|
| Indexation BM25 | O(n × m) | O(n × m) |
| Indexation Dense | O(n × d) | O(n × d) |
| Recherche BM25 | O(n × q) | O(1) |
| Recherche FAISS | O(n) flat, O(log n) IVF | O(n × d) |
| Re-ranking | O(k) | O(1) |

Légende :
- n = nombre de documents
- m = longueur moyenne document
- d = dimension embeddings (768)
- q = longueur query
- k = nombre candidats à re-ranker

---

## 💡 QUESTIONS FRÉQUENTES

**Q : Pourquoi 768 dimensions ?**
R : Compromis optimal entre précision et performance. BERT-base utilise 768, BERT-large 1024.

**Q : Pourquoi normaliser les embeddings ?**
R : Pour que la similarité cosinus = produit scalaire. Sinon, documents longs favorisés.

**Q : Pourquoi 30% BM25 et 70% Dense ?**
R : Ratio optimal trouvé empiriquement. BM25 meilleur pour mots rares, Dense pour sémantique.

**Q : Peut-on changer les poids ?**
R : Oui ! Dans `retrieve()`, ajustez `bm25_weight` et `dense_weight`. Total doit = 1.0.

**Q : Pourquoi re-ranker seulement 10 candidats ?**
R : Cross-Encoder est lent (20ms/doc). Re-ranker 1000 docs = 20 secondes !

---

Voulez-vous que j'explique une partie spécifique plus en détail ?
