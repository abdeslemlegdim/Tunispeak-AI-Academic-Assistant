"""
Unit tests for evaluation metrics.
"""
import pytest
from src.evaluation import QAEvaluator, RetrievalEvaluator, CalibrationEvaluator


def test_exact_match():
    """Test exact match metric."""
    em = QAEvaluator.exact_match("Paris", "Paris")
    assert em == 1.0
    
    em = QAEvaluator.exact_match("Paris", "London")
    assert em == 0.0


def test_f1_score():
    """Test F1 score calculation."""
    f1 = QAEvaluator.f1_score("Paris is the capital", "The capital is Paris")
    assert f1 > 0.5
    
    f1 = QAEvaluator.f1_score("Completely different", "Nothing matches here")
    assert f1 < 0.3


def test_recall_at_k():
    """Test Recall@k metric."""
    retrieved = [[1, 2, 3, 4, 5]]
    relevant = [[2, 4]]
    
    recall = RetrievalEvaluator.recall_at_k(retrieved, relevant, k=5)
    assert recall == 1.0
    
    recall = RetrievalEvaluator.recall_at_k(retrieved, relevant, k=2)
    assert recall == 0.5


def test_brier_score():
    """Test Brier score calculation."""
    confidences = [0.9, 0.8, 0.6, 0.4]
    correctness = [1, 1, 0, 0]
    
    brier = CalibrationEvaluator.brier_score(confidences, correctness)
    assert 0 <= brier <= 1


if __name__ == "__main__":
    pytest.main([__file__])
