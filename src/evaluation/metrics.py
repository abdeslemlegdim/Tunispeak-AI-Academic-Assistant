"""
Evaluation metrics for TuniSpeak Q&A system.
"""
from typing import List, Dict, Any, Tuple
import numpy as np
from sklearn.metrics import ndcg_score
from loguru import logger


class QAEvaluator:
    """
    Evaluates Q&A system performance.
    """
    
    @staticmethod
    def exact_match(predicted: str, ground_truth: str) -> float:
        """
        Calculate Exact Match score.
        
        Args:
            predicted: Predicted answer
            ground_truth: Ground truth answer
            
        Returns:
            1.0 if exact match, 0.0 otherwise
        """
        return float(predicted.strip().lower() == ground_truth.strip().lower())
    
    @staticmethod
    def f1_score(predicted: str, ground_truth: str) -> float:
        """
        Calculate token-level F1 score.
        
        Args:
            predicted: Predicted answer
            ground_truth: Ground truth answer
            
        Returns:
            F1 score
        """
        pred_tokens = set(predicted.lower().split())
        truth_tokens = set(ground_truth.lower().split())
        
        if len(pred_tokens) == 0 or len(truth_tokens) == 0:
            return 0.0
        
        common = pred_tokens.intersection(truth_tokens)
        
        if len(common) == 0:
            return 0.0
        
        precision = len(common) / len(pred_tokens)
        recall = len(common) / len(truth_tokens)
        
        f1 = 2 * (precision * recall) / (precision + recall)
        return f1
    
    @staticmethod
    def evaluate_qa_batch(
        predictions: List[str],
        ground_truths: List[str]
    ) -> Dict[str, float]:
        """
        Evaluate batch of Q&A predictions.
        
        Args:
            predictions: List of predicted answers
            ground_truths: List of ground truth answers
            
        Returns:
            Dictionary with metrics
        """
        if len(predictions) != len(ground_truths):
            raise ValueError("Predictions and ground truths must have same length")
        
        em_scores = []
        f1_scores = []
        
        for pred, truth in zip(predictions, ground_truths):
            em_scores.append(QAEvaluator.exact_match(pred, truth))
            f1_scores.append(QAEvaluator.f1_score(pred, truth))
        
        return {
            "exact_match": np.mean(em_scores),
            "f1": np.mean(f1_scores),
            "num_samples": len(predictions)
        }


class RetrievalEvaluator:
    """
    Evaluates retrieval performance.
    """
    
    @staticmethod
    def recall_at_k(
        retrieved_ids: List[List[int]],
        relevant_ids: List[List[int]],
        k: int = 5
    ) -> float:
        """
        Calculate Recall@k.
        
        Args:
            retrieved_ids: List of retrieved document IDs for each query
            relevant_ids: List of relevant document IDs for each query
            k: Top-k to consider
            
        Returns:
            Average Recall@k
        """
        recalls = []
        
        for retrieved, relevant in zip(retrieved_ids, relevant_ids):
            retrieved_k = set(retrieved[:k])
            relevant_set = set(relevant)
            
            if len(relevant_set) == 0:
                continue
            
            intersection = retrieved_k.intersection(relevant_set)
            recall = len(intersection) / len(relevant_set)
            recalls.append(recall)
        
        return np.mean(recalls) if recalls else 0.0
    
    @staticmethod
    def precision_at_k(
        retrieved_ids: List[List[int]],
        relevant_ids: List[List[int]],
        k: int = 5
    ) -> float:
        """
        Calculate Precision@k.
        
        Args:
            retrieved_ids: List of retrieved document IDs for each query
            relevant_ids: List of relevant document IDs for each query
            k: Top-k to consider
            
        Returns:
            Average Precision@k
        """
        precisions = []
        
        for retrieved, relevant in zip(retrieved_ids, relevant_ids):
            retrieved_k = set(retrieved[:k])
            relevant_set = set(relevant)
            
            if len(retrieved_k) == 0:
                continue
            
            intersection = retrieved_k.intersection(relevant_set)
            precision = len(intersection) / len(retrieved_k)
            precisions.append(precision)
        
        return np.mean(precisions) if precisions else 0.0
    
    @staticmethod
    def mrr(
        retrieved_ids: List[List[int]],
        relevant_ids: List[List[int]]
    ) -> float:
        """
        Calculate Mean Reciprocal Rank (MRR).
        
        Args:
            retrieved_ids: List of retrieved document IDs for each query
            relevant_ids: List of relevant document IDs for each query
            
        Returns:
            MRR score
        """
        reciprocal_ranks = []
        
        for retrieved, relevant in zip(retrieved_ids, relevant_ids):
            relevant_set = set(relevant)
            
            for rank, doc_id in enumerate(retrieved, 1):
                if doc_id in relevant_set:
                    reciprocal_ranks.append(1.0 / rank)
                    break
            else:
                reciprocal_ranks.append(0.0)
        
        return np.mean(reciprocal_ranks) if reciprocal_ranks else 0.0
    
    @staticmethod
    def evaluate_retrieval(
        retrieved_ids: List[List[int]],
        relevant_ids: List[List[int]],
        k_values: List[int] = [1, 3, 5, 10]
    ) -> Dict[str, float]:
        """
        Evaluate retrieval performance with multiple metrics.
        
        Args:
            retrieved_ids: List of retrieved document IDs for each query
            relevant_ids: List of relevant document IDs for each query
            k_values: List of k values to evaluate
            
        Returns:
            Dictionary with metrics
        """
        metrics = {}
        
        for k in k_values:
            metrics[f"recall@{k}"] = RetrievalEvaluator.recall_at_k(
                retrieved_ids, relevant_ids, k
            )
            metrics[f"precision@{k}"] = RetrievalEvaluator.precision_at_k(
                retrieved_ids, relevant_ids, k
            )
        
        metrics["mrr"] = RetrievalEvaluator.mrr(retrieved_ids, relevant_ids)
        
        return metrics


class CalibrationEvaluator:
    """
    Evaluates confidence calibration.
    """
    
    @staticmethod
    def brier_score(
        confidences: List[float],
        correctness: List[int]
    ) -> float:
        """
        Calculate Brier score.
        
        Args:
            confidences: List of confidence scores (0-1)
            correctness: List of binary correctness (0 or 1)
            
        Returns:
            Brier score (lower is better)
        """
        confidences = np.array(confidences)
        correctness = np.array(correctness)
        
        return np.mean((confidences - correctness) ** 2)
    
    @staticmethod
    def expected_calibration_error(
        confidences: List[float],
        correctness: List[int],
        n_bins: int = 10
    ) -> float:
        """
        Calculate Expected Calibration Error (ECE).
        
        Args:
            confidences: List of confidence scores (0-1)
            correctness: List of binary correctness (0 or 1)
            n_bins: Number of bins
            
        Returns:
            ECE score (lower is better)
        """
        confidences = np.array(confidences)
        correctness = np.array(correctness)
        
        bin_boundaries = np.linspace(0, 1, n_bins + 1)
        bin_lowers = bin_boundaries[:-1]
        bin_uppers = bin_boundaries[1:]
        
        ece = 0.0
        
        for bin_lower, bin_upper in zip(bin_lowers, bin_uppers):
            in_bin = (confidences > bin_lower) & (confidences <= bin_upper)
            prop_in_bin = np.mean(in_bin)
            
            if prop_in_bin > 0:
                accuracy_in_bin = np.mean(correctness[in_bin])
                avg_confidence_in_bin = np.mean(confidences[in_bin])
                ece += np.abs(avg_confidence_in_bin - accuracy_in_bin) * prop_in_bin
        
        return ece
    
    @staticmethod
    def evaluate_calibration(
        confidences: List[float],
        correctness: List[int]
    ) -> Dict[str, float]:
        """
        Evaluate confidence calibration.
        
        Args:
            confidences: List of confidence scores
            correctness: List of binary correctness
            
        Returns:
            Dictionary with calibration metrics
        """
        return {
            "brier_score": CalibrationEvaluator.brier_score(confidences, correctness),
            "ece": CalibrationEvaluator.expected_calibration_error(confidences, correctness),
            "avg_confidence": np.mean(confidences),
            "accuracy": np.mean(correctness)
        }


class PerformanceEvaluator:
    """
    Evaluates system performance (latency, throughput).
    """
    
    @staticmethod
    def compute_latency_stats(latencies: List[float]) -> Dict[str, float]:
        """
        Compute latency statistics.
        
        Args:
            latencies: List of latencies in milliseconds
            
        Returns:
            Dictionary with latency statistics
        """
        latencies = np.array(latencies)
        
        return {
            "mean_latency_ms": np.mean(latencies),
            "median_latency_ms": np.median(latencies),
            "p95_latency_ms": np.percentile(latencies, 95),
            "p99_latency_ms": np.percentile(latencies, 99),
            "min_latency_ms": np.min(latencies),
            "max_latency_ms": np.max(latencies),
            "std_latency_ms": np.std(latencies)
        }
    
    @staticmethod
    def compute_throughput(
        num_requests: int,
        total_time_seconds: float
    ) -> float:
        """
        Compute throughput (requests per second).
        
        Args:
            num_requests: Number of requests processed
            total_time_seconds: Total time in seconds
            
        Returns:
            Throughput in requests/second
        """
        return num_requests / total_time_seconds if total_time_seconds > 0 else 0.0


def run_full_evaluation(
    qa_predictions: List[str],
    qa_ground_truths: List[str],
    retrieved_ids: List[List[int]],
    relevant_ids: List[List[int]],
    confidences: List[float],
    correctness: List[int],
    latencies: List[float]
) -> Dict[str, Any]:
    """
    Run full evaluation with all metrics.
    
    Args:
        qa_predictions: QA predictions
        qa_ground_truths: QA ground truths
        retrieved_ids: Retrieved document IDs
        relevant_ids: Relevant document IDs
        confidences: Confidence scores
        correctness: Correctness labels
        latencies: Latency measurements
        
    Returns:
        Complete evaluation results
    """
    logger.info("Running full evaluation...")
    
    results = {
        "qa_metrics": QAEvaluator.evaluate_qa_batch(qa_predictions, qa_ground_truths),
        "retrieval_metrics": RetrievalEvaluator.evaluate_retrieval(retrieved_ids, relevant_ids),
        "calibration_metrics": CalibrationEvaluator.evaluate_calibration(confidences, correctness),
        "performance_metrics": PerformanceEvaluator.compute_latency_stats(latencies)
    }
    
    logger.success("Evaluation complete")
    return results
