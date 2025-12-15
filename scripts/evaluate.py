"""
Script to evaluate the Q&A system on a test set.
"""
import sys
import os
from pathlib import Path
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.retrieval import HybridRetriever
from src.qa import QASystem
from src.language import LanguageNormalizer, LanguageDetector
from src.evaluation import run_full_evaluation
from src.config import settings
from loguru import logger
import time
import argparse


def load_test_set(file_path: str):
    """Load test set from JSON file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def main():
    """Evaluate Q&A system on test set."""
    parser = argparse.ArgumentParser(description="Evaluate TuniSpeak Q&A system")
    parser.add_argument(
        "--test-file",
        type=str,
        required=True,
        help="Path to test set JSON file"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="evaluation_results.json",
        help="Output file for results"
    )
    
    args = parser.parse_args()
    
    logger.info("=" * 80)
    logger.info("TuniSpeak Evaluation")
    logger.info("=" * 80)
    
    # Load test set
    logger.info(f"Loading test set from {args.test_file}...")
    test_data = load_test_set(args.test_file)
    logger.info(f"Loaded {len(test_data)} test examples")
    
    # Initialize components
    logger.info("Initializing components...")
    retriever = HybridRetriever(embedding_model=settings.embedding_model)
    retriever.load_index(settings.index_path)
    
    qa_system = QASystem(
        api_key=settings.openai_api_key if settings.openai_api_key else None,
        model=settings.openai_model
    )
    
    normalizer = LanguageNormalizer(LanguageDetector())
    
    # Run evaluation
    predictions = []
    ground_truths = []
    confidences = []
    latencies = []
    
    logger.info("Running evaluation...")
    for i, example in enumerate(test_data, 1):
        question = example["question"]
        ground_truth = example["answer"]
        
        logger.info(f"Processing {i}/{len(test_data)}: {question[:50]}...")
        
        start_time = time.time()
        
        # Normalize and retrieve
        normalized = normalizer.normalize_query(question)
        contexts = retriever.retrieve(normalized["normalized"], top_k=10, rerank_top_k=3)
        
        # Generate answer
        result = qa_system.generate_answer(question, contexts, normalized["language"])
        
        elapsed = (time.time() - start_time) * 1000
        
        predictions.append(result["answer"])
        ground_truths.append(ground_truth)
        confidences.append(result["confidence"])
        latencies.append(elapsed)
    
    # Compute correctness (simplified F1 > 0.5)
    from src.evaluation import QAEvaluator
    correctness = [
        int(QAEvaluator.f1_score(pred, truth) > 0.5)
        for pred, truth in zip(predictions, ground_truths)
    ]
    
    # Run full evaluation
    logger.info("Computing metrics...")
    results = run_full_evaluation(
        qa_predictions=predictions,
        qa_ground_truths=ground_truths,
        retrieved_ids=[],  # Would need to track for retrieval metrics
        relevant_ids=[],
        confidences=confidences,
        correctness=correctness,
        latencies=latencies
    )
    
    # Display results
    logger.info("=" * 80)
    logger.success("EVALUATION RESULTS")
    logger.info("=" * 80)
    
    logger.info("\nQ&A Metrics:")
    for metric, value in results["qa_metrics"].items():
        logger.info(f"  {metric}: {value:.4f}")
    
    logger.info("\nCalibration Metrics:")
    for metric, value in results["calibration_metrics"].items():
        logger.info(f"  {metric}: {value:.4f}")
    
    logger.info("\nPerformance Metrics:")
    for metric, value in results["performance_metrics"].items():
        logger.info(f"  {metric}: {value:.2f}")
    
    # Save results
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    logger.success(f"\nResults saved to {args.output}")
    logger.info("=" * 80)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
