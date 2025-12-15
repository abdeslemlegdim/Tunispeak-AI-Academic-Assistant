"""
Hybrid retrieval system combining BM25 (sparse) and dense embeddings.
"""
from typing import List, Dict, Any, Optional
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
import faiss
from loguru import logger
import pickle
from pathlib import Path


class HybridRetriever:
    """
    Hybrid retrieval combining BM25 (sparse) and dense embeddings with re-ranking.
    """
    
    def __init__(
        self,
        embedding_model: str = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2",
        reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-12-v2",
        use_reranker: bool = True
    ):
        """
        Initialize hybrid retriever.
        
        Args:
            embedding_model: Sentence transformer model for dense embeddings
            reranker_model: Cross-encoder model for re-ranking
            use_reranker: Whether to use re-ranking
        """
        logger.info(f"Initializing HybridRetriever with model: {embedding_model}")
        
        self.embedding_model = SentenceTransformer(embedding_model)
        self.use_reranker = use_reranker
        
        if use_reranker:
            logger.info(f"Loading re-ranker: {reranker_model}")
            self.reranker = CrossEncoder(reranker_model)
        else:
            self.reranker = None
        
        self.bm25 = None
        self.faiss_index = None
        self.documents = []
        self.tokenized_docs = []
        
    def index_documents(self, documents: List[Dict[str, Any]]):
        """
        Index documents for retrieval.
        
        Args:
            documents: List of document chunks with 'text' and 'metadata'
        """
        logger.info(f"Indexing {len(documents)} documents")
        self.documents = documents
        
        # Extract texts
        texts = [doc["text"] for doc in documents]
        
        # BM25 indexing (sparse)
        logger.info("Creating BM25 index...")
        self.tokenized_docs = [text.lower().split() for text in texts]
        self.bm25 = BM25Okapi(self.tokenized_docs)
        
        # Dense embeddings indexing
        logger.info("Creating dense embeddings...")
        embeddings = self.embedding_model.encode(
            texts,
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        # FAISS indexing
        logger.info("Creating FAISS index...")
        dimension = embeddings.shape[1]
        self.faiss_index = faiss.IndexFlatIP(dimension)  # Inner product (cosine similarity)
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        self.faiss_index.add(embeddings)
        
        logger.success(f"Successfully indexed {len(documents)} documents")
    
    def retrieve_bm25(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        Retrieve documents using BM25.
        
        Args:
            query: Search query
            top_k: Number of documents to retrieve
            
        Returns:
            List of retrieved documents with scores
        """
        if self.bm25 is None:
            raise ValueError("BM25 index not initialized. Call index_documents first.")
        
        tokenized_query = query.lower().split()
        scores = self.bm25.get_scores(tokenized_query)
        
        # Get top-k indices
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            results.append({
                "document": self.documents[idx],
                "score": float(scores[idx]),
                "retrieval_method": "bm25"
            })
        
        return results
    
    def retrieve_dense(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        Retrieve documents using dense embeddings.
        
        Args:
            query: Search query
            top_k: Number of documents to retrieve
            
        Returns:
            List of retrieved documents with scores
        """
        if self.faiss_index is None:
            raise ValueError("FAISS index not initialized. Call index_documents first.")
        
        # Encode query
        query_embedding = self.embedding_model.encode(
            [query],
            convert_to_numpy=True
        )
        faiss.normalize_L2(query_embedding)
        
        # Search
        scores, indices = self.faiss_index.search(query_embedding, top_k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx != -1:  # Valid index
                results.append({
                    "document": self.documents[idx],
                    "score": float(score),
                    "retrieval_method": "dense"
                })
        
        return results
    
    def rerank(self, query: str, candidates: List[Dict[str, Any]], top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Re-rank candidates using cross-encoder.
        
        Args:
            query: Search query
            candidates: Candidate documents
            top_k: Number of documents to return
            
        Returns:
            Re-ranked documents
        """
        if not self.use_reranker or self.reranker is None:
            return candidates[:top_k]
        
        if not candidates:
            return []
        
        # Prepare pairs for cross-encoder
        pairs = [[query, cand["document"]["text"]] for cand in candidates]
        
        # Get scores
        scores = self.reranker.predict(pairs)
        
        # Add rerank scores
        for i, score in enumerate(scores):
            candidates[i]["rerank_score"] = float(score)
        
        # Sort by rerank score
        reranked = sorted(candidates, key=lambda x: x["rerank_score"], reverse=True)
        
        return reranked[:top_k]
    
    def retrieve(
        self,
        query: str,
        top_k: int = 10,
        rerank_top_k: int = 3,
        bm25_weight: float = 0.3,
        dense_weight: float = 0.7
    ) -> List[Dict[str, Any]]:
        """
        Hybrid retrieval combining BM25 and dense retrieval with optional re-ranking.
        
        Args:
            query: Search query
            top_k: Number of candidates to retrieve before re-ranking
            rerank_top_k: Number of documents to return after re-ranking
            bm25_weight: Weight for BM25 scores
            dense_weight: Weight for dense scores
            
        Returns:
            List of retrieved and re-ranked documents
        """
        logger.info(f"Retrieving documents for query: {query[:50]}...")
        
        # Retrieve from both methods
        bm25_results = self.retrieve_bm25(query, top_k)
        dense_results = self.retrieve_dense(query, top_k)
        
        # Combine results with weighted scores
        doc_scores = {}
        
        # Normalize and weight BM25 scores
        if bm25_results:
            max_bm25 = max(r["score"] for r in bm25_results)
            for result in bm25_results:
                doc_id = id(result["document"])
                normalized_score = result["score"] / max_bm25 if max_bm25 > 0 else 0
                doc_scores[doc_id] = {
                    "document": result["document"],
                    "score": normalized_score * bm25_weight
                }
        
        # Add dense scores
        for result in dense_results:
            doc_id = id(result["document"])
            if doc_id in doc_scores:
                doc_scores[doc_id]["score"] += result["score"] * dense_weight
            else:
                doc_scores[doc_id] = {
                    "document": result["document"],
                    "score": result["score"] * dense_weight
                }
        
        # Sort by combined score
        combined_results = sorted(
            doc_scores.values(),
            key=lambda x: x["score"],
            reverse=True
        )[:top_k]
        
        # Re-rank if enabled
        if self.use_reranker:
            logger.info("Re-ranking results...")
            final_results = self.rerank(query, combined_results, rerank_top_k)
        else:
            final_results = combined_results[:rerank_top_k]
        
        logger.success(f"Retrieved {len(final_results)} documents")
        return final_results
    
    def save_index(self, path: str):
        """
        Save index to disk.
        
        Args:
            path: Directory path to save index
        """
        logger.info(f"Saving index to {path}")
        path = Path(path)
        path.mkdir(parents=True, exist_ok=True)
        
        # Save BM25
        with open(path / "bm25.pkl", "wb") as f:
            pickle.dump({
                "bm25": self.bm25,
                "tokenized_docs": self.tokenized_docs
            }, f)
        
        # Save FAISS index
        faiss.write_index(self.faiss_index, str(path / "faiss.index"))
        
        # Save documents
        with open(path / "documents.pkl", "wb") as f:
            pickle.dump(self.documents, f)
        
        logger.success(f"Index saved to {path}")
    
    def load_index(self, path: str):
        """
        Load index from disk.
        
        Args:
            path: Directory path to load index from
        """
        logger.info(f"Loading index from {path}")
        path = Path(path)
        
        # Load BM25
        with open(path / "bm25.pkl", "rb") as f:
            data = pickle.load(f)
            self.bm25 = data["bm25"]
            self.tokenized_docs = data["tokenized_docs"]
        
        # Load FAISS index
        self.faiss_index = faiss.read_index(str(path / "faiss.index"))
        
        # Load documents
        with open(path / "documents.pkl", "rb") as f:
            self.documents = pickle.load(f)
        
        logger.success(f"Index loaded from {path}")
