"""
Script to test the Q&A system with sample questions.
"""
import sys
import os
from pathlib import Path
import asyncio

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.retrieval import HybridRetriever
from src.qa import QASystem
from src.language import LanguageDetector, LanguageNormalizer
from src.config import settings
from loguru import logger
import time


# Sample questions in different languages
SAMPLE_QUESTIONS = [
    {
        "question": "Comment puis-je m'inscrire à un cours?",
        "language": "fr"
    },
    {
        "question": "كيف يمكنني التسجيل في دورة؟",
        "language": "ar"
    },
    {
        "question": "Kifech naamel inscription fi cours?",
        "language": "tn"
    },
    {
        "question": "Quels sont les documents nécessaires pour l'inscription?",
        "language": "fr"
    },
]


def main():
    """Test Q&A system with sample questions."""
    logger.info("=" * 80)
    logger.info("TuniSpeak Q&A System Test")
    logger.info("=" * 80)
    
    # Check if index exists
    index_path = settings.index_path
    if not os.path.exists(index_path):
        logger.error(f"Index not found at {index_path}")
        logger.error("Please run 'python scripts/index_documents.py' first")
        return 1
    
    # Initialize components
    logger.info("Loading retrieval system...")
    retriever = HybridRetriever(embedding_model=settings.embedding_model)
    retriever.load_index(index_path)
    
    logger.info("Initializing Q&A system...")
    qa_system = QASystem(
        api_key=settings.openai_api_key if settings.openai_api_key else None,
        model=settings.openai_model
    )
    
    logger.info("Initializing language detector...")
    language_detector = LanguageDetector()
    language_normalizer = LanguageNormalizer(language_detector)
    
    logger.info("=" * 80)
    
    # Test each question
    for i, sample in enumerate(SAMPLE_QUESTIONS, 1):
        question = sample["question"]
        expected_lang = sample["language"]
        
        logger.info(f"\n{'=' * 80}")
        logger.info(f"Question {i}/{len(SAMPLE_QUESTIONS)}")
        logger.info(f"{'=' * 80}")
        logger.info(f"Q: {question}")
        logger.info(f"Expected language: {expected_lang}")
        
        start_time = time.time()
        
        # Detect and normalize
        normalized = language_normalizer.normalize_query(question)
        logger.info(f"Detected language: {normalized['language']}")
        logger.info(f"Confidence: {normalized['confidence']:.2f}")
        
        # Retrieve
        contexts = retriever.retrieve(
            query=normalized["normalized"],
            top_k=settings.top_k_retrieval,
            rerank_top_k=3
        )
        
        logger.info(f"Retrieved {len(contexts)} documents")
        
        # Generate answer
        result = qa_system.generate_answer(
            question=question,
            contexts=contexts,
            language=normalized["language"]
        )
        
        elapsed = (time.time() - start_time) * 1000
        
        # Display results
        logger.info("-" * 80)
        logger.success(f"ANSWER:")
        print(result["answer"])
        logger.info("-" * 80)
        logger.info(f"Confidence: {result['confidence']:.2f}")
        logger.info(f"Processing time: {elapsed:.2f}ms")
        
        if result["sources"]:
            logger.info(f"Sources ({len(result['sources'])}):")
            for source in result["sources"]:
                logger.info(f"  - {source['filename']}")
        
        logger.info("=" * 80)
    
    logger.success("Test completed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
