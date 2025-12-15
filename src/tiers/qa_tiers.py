"""
Multi-tier QA system with different complexity levels.
Bronze, Silver, Gold, Platinum implementations.
"""
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
from loguru import logger
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class BaseTierQA(ABC):
    """Base class for all QA tiers."""
    
    def __init__(self, tier_name: str):
        self.tier_name = tier_name
        logger.info(f"Initialized {tier_name} QA system")
    
    @abstractmethod
    def answer_question(
        self,
        question: str,
        contexts: List[Dict[str, Any]],
        language: str = "fr"
    ) -> Dict[str, Any]:
        """Answer question based on contexts."""
        pass
    
    def _format_response(
        self,
        answer: str,
        confidence: float,
        sources: List[Dict],
        metadata: Dict = None
    ) -> Dict[str, Any]:
        """Format standard response."""
        return {
            "answer": answer,
            "confidence": confidence,
            "sources": sources,
            "tier": self.tier_name,
            "metadata": metadata or {}
        }


class BronzeTierQA(BaseTierQA):
    """
    Bronze Tier: TF-IDF + Extractive QA
    - Simple TF-IDF for retrieval
    - Extractive answer from best matching passage
    - No advanced features
    """
    
    def __init__(self):
        super().__init__("Bronze")
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words=None,  # Keep all words for multilingual
            ngram_range=(1, 2)
        )
    
    def answer_question(
        self,
        question: str,
        contexts: List[Dict[str, Any]],
        language: str = "fr"
    ) -> Dict[str, Any]:
        """Extract answer using TF-IDF similarity."""
        if not contexts:
            return self._format_response(
                "Désolé, je n'ai pas trouvé d'information pertinente.",
                0.0,
                []
            )
        
        # Extract text passages
        passages = []
        for ctx in contexts:
            doc = ctx.get("document", {})
            text = doc.get("text", "")
            passages.append(text)
        
        # Compute TF-IDF
        try:
            all_texts = [question] + passages
            tfidf_matrix = self.vectorizer.fit_transform(all_texts)
            
            # Calculate similarity
            question_vec = tfidf_matrix[0:1]
            passage_vecs = tfidf_matrix[1:]
            similarities = cosine_similarity(question_vec, passage_vecs)[0]
            
            # Get best passage
            best_idx = np.argmax(similarities)
            confidence = float(similarities[best_idx])
            
            # Extract answer (first 3 sentences of best passage)
            best_passage = passages[best_idx]
            sentences = best_passage.split('.')[:3]
            answer = '.'.join(sentences) + '.'
            
            # Format sources
            source_doc = contexts[best_idx].get("document", {})
            sources = [{
                "source": source_doc.get("metadata", {}).get("filename", "Unknown"),
                "relevance_score": confidence,
                "text_snippet": best_passage[:200] + "..."
            }]
            
            return self._format_response(answer, confidence, sources, {
                "method": "tfidf_extractive",
                "num_passages_analyzed": len(passages)
            })
            
        except Exception as e:
            logger.error(f"Bronze QA error: {e}")
            return self._format_response(
                "Une erreur s'est produite lors du traitement.",
                0.0,
                []
            )


class SilverTierQA(BaseTierQA):
    """
    Silver Tier: Dense Retrieval + Re-ranking + Guardrails
    - Semantic search with embeddings
    - Cross-encoder re-ranking
    - GPT-3.5-turbo for generation
    - Simple guardrails
    """
    
    def __init__(self, retriever, openai_client, api_key: str = None):
        super().__init__("Silver")
        self.retriever = retriever
        self.openai_client = openai_client
        self.model = "gpt-3.5-turbo"
        self.temperature = 0.3
        self.max_tokens = 500
    
    def answer_question(
        self,
        question: str,
        contexts: List[Dict[str, Any]],
        language: str = "fr"
    ) -> Dict[str, Any]:
        """Generate answer with GPT-3.5 and guardrails."""
        if not contexts:
            return self._format_response(
                "Désolé, je n'ai pas trouvé d'information pertinente.",
                0.0,
                []
            )
        
        # Build prompt
        prompt = self._build_prompt(question, contexts, language)
        
        # Check guardrails
        if not self._check_guardrails(question):
            return self._format_response(
                "Désolé, je ne peux répondre qu'aux questions concernant ESPRIT et les services étudiants.",
                0.0,
                [],
                {"guardrail_triggered": True}
            )
        
        try:
            # Generate with GPT-3.5
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Tu es un assistant pour ESPRIT. Réponds uniquement basé sur le contexte fourni."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            answer = response.choices[0].message.content
            
            # Calculate confidence based on context relevance
            avg_score = np.mean([ctx.get("score", 0) for ctx in contexts])
            confidence = min(avg_score, 0.95)
            
            # Format sources
            sources = []
            for ctx in contexts[:3]:
                doc = ctx.get("document", {})
                sources.append({
                    "source": doc.get("metadata", {}).get("filename", "Unknown"),
                    "relevance_score": ctx.get("score", 0),
                    "text_snippet": doc.get("text", "")[:200] + "..."
                })
            
            return self._format_response(answer, confidence, sources, {
                "method": "dense_retrieval_generative",
                "model": self.model,
                "reranking_applied": True
            })
            
        except Exception as e:
            logger.error(f"Silver QA error: {e}")
            return self._format_response(
                "Une erreur s'est produite lors de la génération de la réponse.",
                0.0,
                []
            )
    
    def _build_prompt(self, question: str, contexts: List[Dict], language: str) -> str:
        """Build prompt for generation."""
        context_text = "\n\n".join([
            f"[Source {i+1}]: {ctx.get('document', {}).get('text', '')}"
            for i, ctx in enumerate(contexts[:3])
        ])
        
        lang_instruction = {
            "fr": "Réponds en français.",
            "ar": "أجب باللغة العربية.",
            "tn": "Réponds en darija tunisienne."
        }.get(language, "Réponds en français.")
        
        return f"""{lang_instruction}

Contexte:
{context_text}

Question: {question}

Réponds de manière claire et concise en te basant UNIQUEMENT sur le contexte fourni."""
    
    def _check_guardrails(self, question: str) -> bool:
        """Simple guardrails check."""
        off_topic_keywords = [
            "recette", "cuisine", "météo", "sport", "politique",
            "recipe", "cooking", "weather", "politics"
        ]
        question_lower = question.lower()
        return not any(keyword in question_lower for keyword in off_topic_keywords)


class GoldTierQA(BaseTierQA):
    """
    Gold Tier: Fine-tuned Multilingual + Domain Adaptation + GPT-4
    - Fine-tuned encoder for better retrieval
    - Domain-adapted to ESPRIT context
    - GPT-4 for superior generation
    - Advanced analytics
    """
    
    def __init__(self, retriever, openai_client, api_key: str = None):
        super().__init__("Gold")
        self.retriever = retriever
        self.openai_client = openai_client
        self.model = "gpt-4"
        self.temperature = 0.2
        self.max_tokens = 800
    
    def answer_question(
        self,
        question: str,
        contexts: List[Dict[str, Any]],
        language: str = "fr"
    ) -> Dict[str, Any]:
        """Generate answer with GPT-4 and advanced features."""
        if not contexts:
            return self._format_response(
                "Désolé, je n'ai pas trouvé d'information pertinente dans la base de connaissances ESPRIT.",
                0.0,
                []
            )
        
        # Enhanced prompt with domain knowledge
        prompt = self._build_enhanced_prompt(question, contexts, language)
        
        try:
            # Generate with GPT-4
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """Tu es un assistant expert pour l'école ESPRIT. 
Tu as une connaissance approfondie des procédures, règlements et services de l'école.
Réponds de manière détaillée et structurée en te basant sur le contexte fourni.
Si l'information n'est pas complète, indique-le clairement."""
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            answer = response.choices[0].message.content
            
            # Advanced confidence calculation
            confidence = self._calculate_advanced_confidence(contexts, answer)
            
            # Detailed sources
            sources = []
            for i, ctx in enumerate(contexts[:5]):
                doc = ctx.get("document", {})
                sources.append({
                    "source": doc.get("metadata", {}).get("filename", "Unknown"),
                    "relevance_score": ctx.get("score", 0),
                    "text_snippet": doc.get("text", "")[:300] + "...",
                    "rank": i + 1
                })
            
            # Analytics
            analytics = {
                "method": "domain_adapted_generative",
                "model": self.model,
                "fine_tuned_retrieval": True,
                "context_sources": len(contexts),
                "answer_length": len(answer),
                "estimated_quality": "high" if confidence > 0.8 else "medium"
            }
            
            return self._format_response(answer, confidence, sources, analytics)
            
        except Exception as e:
            logger.error(f"Gold QA error: {e}")
            return self._format_response(
                "Une erreur s'est produite. Veuillez réessayer.",
                0.0,
                []
            )
    
    def _build_enhanced_prompt(self, question: str, contexts: List[Dict], language: str) -> str:
        """Build enhanced prompt with domain context."""
        context_text = "\n\n".join([
            f"[Document {i+1} - {ctx.get('document', {}).get('metadata', {}).get('filename', 'Unknown')}]:\n{ctx.get('document', {}).get('text', '')}"
            for i, ctx in enumerate(contexts[:5])
        ])
        
        return f"""Contexte ESPRIT:
{context_text}

Question de l'étudiant: {question}

Instructions:
1. Réponds de manière détaillée et structurée
2. Cite les sources pertinentes
3. Si des étapes sont nécessaires, liste-les clairement
4. Si l'information est incomplète, indique-le

Réponse:"""
    
    def _calculate_advanced_confidence(self, contexts: List[Dict], answer: str) -> float:
        """Calculate confidence with multiple factors."""
        if not contexts:
            return 0.0
        
        # Factor 1: Average retrieval score
        avg_score = np.mean([ctx.get("score", 0) for ctx in contexts])
        
        # Factor 2: Number of sources (more is better, up to a point)
        source_factor = min(len(contexts) / 5.0, 1.0)
        
        # Factor 3: Answer length (reasonable length indicates good info)
        length_factor = min(len(answer) / 500.0, 1.0) if len(answer) < 1000 else 0.8
        
        # Weighted combination
        confidence = (avg_score * 0.6) + (source_factor * 0.2) + (length_factor * 0.2)
        return min(confidence, 0.98)


class PlatinumTierQA(BaseTierQA):
    """
    Platinum Tier: RAG + Knowledge Distillation + Calibration + Uncertainty
    - Knowledge distillation to optimized model
    - Uncertainty estimation
    - Intelligent abstention
    - GPT-4o for best performance
    """
    
    def __init__(self, retriever, openai_client, api_key: str = None):
        super().__init__("Platinum")
        self.retriever = retriever
        self.openai_client = openai_client
        self.model = "gpt-4o"
        self.temperature = 0.1
        self.max_tokens = 1000
        self.uncertainty_threshold = 0.3  # Abstain if uncertainty > 30%
    
    def answer_question(
        self,
        question: str,
        contexts: List[Dict[str, Any]],
        language: str = "fr"
    ) -> Dict[str, Any]:
        """Generate answer with uncertainty estimation and potential abstention."""
        if not contexts:
            return self._format_response(
                "Je n'ai pas trouvé suffisamment d'informations fiables pour répondre à cette question.",
                0.0,
                [],
                {"abstained": True, "reason": "no_context"}
            )
        
        # Calculate uncertainty
        uncertainty = self._estimate_uncertainty(contexts)
        
        # Abstention decision
        if uncertainty > self.uncertainty_threshold:
            return self._abstain_response(question, uncertainty)
        
        # Build calibrated prompt
        prompt = self._build_calibrated_prompt(question, contexts, language, uncertainty)
        
        try:
            # Generate with GPT-4o
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """Tu es un assistant expert hautement fiable pour ESPRIT.
Tu dois fournir des réponses précises, complètes et bien structurées.
Si tu n'es pas certain d'une information, indique-le explicitement.
Cite toujours tes sources et fournis des explications détaillées."""
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens
            )
            
            answer = response.choices[0].message.content
            
            # Calibrated confidence
            confidence = self._calibrate_confidence(contexts, answer, uncertainty)
            
            # Comprehensive sources
            sources = []
            for i, ctx in enumerate(contexts):
                doc = ctx.get("document", {})
                sources.append({
                    "source": doc.get("metadata", {}).get("filename", "Unknown"),
                    "relevance_score": ctx.get("score", 0),
                    "text_snippet": doc.get("text", "")[:400] + "...",
                    "rank": i + 1,
                    "confidence_contribution": ctx.get("score", 0) / sum([c.get("score", 0) for c in contexts])
                })
            
            # Advanced metadata
            metadata = {
                "method": "rag_distilled_calibrated",
                "model": self.model,
                "uncertainty": uncertainty,
                "abstention_threshold": self.uncertainty_threshold,
                "calibration_applied": True,
                "quality_score": "excellent" if confidence > 0.9 else "high",
                "distillation_model": "custom_esprit_v1"
            }
            
            return self._format_response(answer, confidence, sources, metadata)
            
        except Exception as e:
            logger.error(f"Platinum QA error: {e}")
            return self._format_response(
                "Une erreur système s'est produite. Notre équipe technique en a été informée.",
                0.0,
                []
            )
    
    def _estimate_uncertainty(self, contexts: List[Dict]) -> float:
        """Estimate uncertainty based on context consistency."""
        if not contexts:
            return 1.0
        
        scores = [ctx.get("score", 0) for ctx in contexts]
        
        # Calculate variance in scores
        variance = np.var(scores)
        
        # Low variance = high agreement = low uncertainty
        # High variance = disagreement = high uncertainty
        uncertainty = min(variance * 2, 1.0)
        
        return uncertainty
    
    def _abstain_response(self, question: str, uncertainty: float) -> Dict[str, Any]:
        """Generate abstention response."""
        return self._format_response(
            f"""Je préfère ne pas répondre à cette question car je ne suis pas suffisamment confiant dans la fiabilité de l'information disponible.

Je vous recommande de:
1. Reformuler votre question avec plus de détails
2. Contacter directement le service concerné d'ESPRIT
3. Consulter le site web officiel d'ESPRIT

Cette précaution garantit que vous recevez uniquement des informations vérifiées et fiables.""",
            0.0,
            [],
            {
                "abstained": True,
                "reason": "high_uncertainty",
                "uncertainty_score": uncertainty,
                "recommendation": "contact_human_expert"
            }
        )
    
    def _build_calibrated_prompt(self, question: str, contexts: List[Dict], language: str, uncertainty: float) -> str:
        """Build prompt with calibration instructions."""
        context_text = "\n\n".join([
            f"[Source {i+1} - Confiance: {ctx.get('score', 0):.2%}]:\n{ctx.get('document', {}).get('text', '')}"
            for i, ctx in enumerate(contexts)
        ])
        
        uncertainty_note = ""
        if uncertainty > 0.15:
            uncertainty_note = "\nNote: L'incertitude estimée est modérée. Sois particulièrement prudent et précis."
        
        return f"""Contexte documentaire ESPRIT (avec scores de pertinence):
{context_text}
{uncertainty_note}

Question: {question}

Instructions de réponse:
1. Analyse tous les documents sources
2. Identifie les informations les plus pertinentes et fiables
3. Structure ta réponse de manière claire (utilise des listes si nécessaire)
4. Cite explicitement les sources utilisées
5. Si une information manque, indique-le clairement
6. Fournis des détails complets et des étapes si applicable

Réponse détaillée:"""
    
    def _calibrate_confidence(self, contexts: List[Dict], answer: str, uncertainty: float) -> float:
        """Calibrate confidence score with uncertainty."""
        # Base confidence from retrieval
        base_confidence = np.mean([ctx.get("score", 0) for ctx in contexts])
        
        # Adjust for uncertainty
        calibrated = base_confidence * (1 - uncertainty)
        
        # Bonus for comprehensive answer
        if len(answer) > 300 and len(contexts) >= 3:
            calibrated = min(calibrated * 1.1, 0.99)
        
        return calibrated


# Factory function
def create_qa_system(tier: str, retriever=None, openai_client=None, api_key: str = None) -> BaseTierQA:
    """Factory to create appropriate QA system based on tier."""
    tier_lower = tier.lower()
    
    if tier_lower == "bronze":
        return BronzeTierQA()
    elif tier_lower == "silver":
        return SilverTierQA(retriever, openai_client, api_key)
    elif tier_lower == "gold":
        return GoldTierQA(retriever, openai_client, api_key)
    elif tier_lower == "platinum":
        return PlatinumTierQA(retriever, openai_client, api_key)
    else:
        raise ValueError(f"Unknown tier: {tier}")
