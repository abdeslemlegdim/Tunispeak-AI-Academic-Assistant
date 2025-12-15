"""
Unit tests for language detection.
"""
import pytest
from src.language import LanguageDetector, LanguageNormalizer


def test_french_detection():
    """Test French language detection."""
    detector = LanguageDetector()
    
    result = detector.detect_language("Comment puis-je m'inscrire à un cours?")
    
    assert result["language"] == "fr"
    assert result["confidence"] > 0.8


def test_arabic_detection():
    """Test Arabic language detection."""
    detector = LanguageDetector()
    
    result = detector.detect_language("كيف يمكنني التسجيل؟")
    
    assert result["language"] == "ar"


def test_darija_detection():
    """Test Darija detection."""
    detector = LanguageDetector()
    
    result = detector.detect_language("Kifech naamel inscription?")
    
    assert result["is_darija"] == True


def test_query_normalization():
    """Test query normalization."""
    normalizer = LanguageNormalizer()
    
    result = normalizer.normalize_query("  Multiple   spaces  ")
    
    assert result["normalized"] == "Multiple spaces"


if __name__ == "__main__":
    pytest.main([__file__])
