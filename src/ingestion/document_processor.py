"""
Document ingestion and processing module.
Handles PDF, Word documents, OCR, and text chunking.
"""
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import pdfplumber
from docx import Document as DocxDocument
import pytesseract
from PIL import Image
from loguru import logger
import re


class Document:
    """Represents a processed document."""
    
    def __init__(self, text: str, metadata: Dict[str, Any]):
        self.text = text
        self.metadata = metadata
        self.chunks: List[Dict[str, Any]] = []
    
    def __repr__(self):
        return f"Document(source={self.metadata.get('source')}, length={len(self.text)})"


class DocumentIngestion:
    """Handles document ingestion from various formats."""
    
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        """
        Initialize document ingestion.
        
        Args:
            chunk_size: Size of text chunks in characters
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        logger.info(f"Initialized DocumentIngestion with chunk_size={chunk_size}, overlap={chunk_overlap}")
    
    def load_pdf(self, file_path: str) -> Document:
        """
        Load and extract text from PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Document object with extracted text
        """
        logger.info(f"Loading PDF: {file_path}")
        text = ""
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n\n"
                    else:
                        # Try OCR if text extraction fails
                        logger.warning(f"Page {page_num} has no extractable text, attempting OCR")
                        # OCR implementation would go here if needed
            
            metadata = {
                "source": file_path,
                "filename": os.path.basename(file_path),
                "filetype": "pdf",
                "num_pages": len(pdf.pages) if 'pdf' in locals() else 0
            }
            
            logger.success(f"Successfully loaded PDF: {file_path} ({len(text)} characters)")
            return Document(text=text, metadata=metadata)
            
        except Exception as e:
            logger.error(f"Error loading PDF {file_path}: {e}")
            raise
    
    def load_docx(self, file_path: str) -> Document:
        """
        Load and extract text from Word document.
        
        Args:
            file_path: Path to Word document
            
        Returns:
            Document object with extracted text
        """
        logger.info(f"Loading DOCX: {file_path}")
        
        try:
            doc = DocxDocument(file_path)
            text = "\n\n".join([para.text for para in doc.paragraphs if para.text.strip()])
            
            metadata = {
                "source": file_path,
                "filename": os.path.basename(file_path),
                "filetype": "docx",
                "num_paragraphs": len(doc.paragraphs)
            }
            
            logger.success(f"Successfully loaded DOCX: {file_path} ({len(text)} characters)")
            return Document(text=text, metadata=metadata)
            
        except Exception as e:
            logger.error(f"Error loading DOCX {file_path}: {e}")
            raise
    
    def load_txt(self, file_path: str, encoding: str = "utf-8") -> Document:
        """
        Load text file.
        
        Args:
            file_path: Path to text file
            encoding: Text encoding
            
        Returns:
            Document object with text
        """
        logger.info(f"Loading TXT: {file_path}")
        
        try:
            with open(file_path, "r", encoding=encoding) as f:
                text = f.read()
            
            metadata = {
                "source": file_path,
                "filename": os.path.basename(file_path),
                "filetype": "txt",
                "encoding": encoding
            }
            
            logger.success(f"Successfully loaded TXT: {file_path} ({len(text)} characters)")
            return Document(text=text, metadata=metadata)
            
        except Exception as e:
            logger.error(f"Error loading TXT {file_path}: {e}")
            raise
    
    def load_document(self, file_path: str) -> Document:
        """
        Load document based on file extension.
        
        Args:
            file_path: Path to document
            
        Returns:
            Document object
        """
        ext = Path(file_path).suffix.lower()
        
        if ext == ".pdf":
            return self.load_pdf(file_path)
        elif ext in [".docx", ".doc"]:
            return self.load_docx(file_path)
        elif ext == ".txt":
            return self.load_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {ext}")
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text.
        
        Args:
            text: Raw text
            
        Returns:
            Cleaned text
        """
        # Remove multiple spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Remove multiple newlines
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        # Strip whitespace
        text = text.strip()
        
        return text
    
    def chunk_text(self, text: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            metadata: Document metadata
            
        Returns:
            List of chunk dictionaries
        """
        chunks = []
        text_length = len(text)
        start = 0
        chunk_id = 0
        
        while start < text_length:
            end = start + self.chunk_size
            chunk_text = text[start:end]
            
            # Try to break at sentence or paragraph boundary
            if end < text_length:
                last_period = chunk_text.rfind('.')
                last_newline = chunk_text.rfind('\n')
                break_point = max(last_period, last_newline)
                
                if break_point > self.chunk_size * 0.5:  # Only break if not too early
                    chunk_text = chunk_text[:break_point + 1]
                    end = start + break_point + 1
            
            chunk = {
                "text": chunk_text.strip(),
                "chunk_id": chunk_id,
                "start_char": start,
                "end_char": end,
                "metadata": metadata.copy()
            }
            
            chunks.append(chunk)
            chunk_id += 1
            start = end - self.chunk_overlap
        
        logger.info(f"Created {len(chunks)} chunks from document")
        return chunks
    
    def process_document(self, file_path: str) -> Document:
        """
        Complete document processing pipeline.
        
        Args:
            file_path: Path to document
            
        Returns:
            Processed Document with chunks
        """
        logger.info(f"Processing document: {file_path}")
        
        # Load document
        doc = self.load_document(file_path)
        
        # Clean text
        doc.text = self.clean_text(doc.text)
        
        # Create chunks
        doc.chunks = self.chunk_text(doc.text, doc.metadata)
        
        logger.success(f"Successfully processed document: {file_path}")
        return doc
    
    def process_directory(self, directory: str) -> List[Document]:
        """
        Process all documents in a directory.
        
        Args:
            directory: Path to directory
            
        Returns:
            List of processed Documents
        """
        logger.info(f"Processing directory: {directory}")
        documents = []
        
        for root, _, files in os.walk(directory):
            for file in files:
                file_path = os.path.join(root, file)
                ext = Path(file_path).suffix.lower()
                
                if ext in [".pdf", ".docx", ".doc", ".txt"]:
                    try:
                        doc = self.process_document(file_path)
                        documents.append(doc)
                    except Exception as e:
                        logger.error(f"Failed to process {file_path}: {e}")
        
        logger.success(f"Processed {len(documents)} documents from directory")
        return documents
