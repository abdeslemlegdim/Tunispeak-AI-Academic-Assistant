"""
Unit tests for document ingestion.
"""
import pytest
from src.ingestion import DocumentIngestion


def test_chunk_text():
    """Test text chunking functionality."""
    processor = DocumentIngestion(chunk_size=100, chunk_overlap=20)
    
    text = "This is a test. " * 20
    metadata = {"source": "test.txt"}
    
    chunks = processor.chunk_text(text, metadata)
    
    assert len(chunks) > 0
    assert all(len(chunk["text"]) <= 100 for chunk in chunks)


def test_clean_text():
    """Test text cleaning."""
    processor = DocumentIngestion()
    
    text = "  Multiple   spaces   and\n\n\n\nmultiple newlines  "
    cleaned = processor.clean_text(text)
    
    assert "  " not in cleaned
    assert "\n\n\n" not in cleaned


if __name__ == "__main__":
    pytest.main([__file__])
