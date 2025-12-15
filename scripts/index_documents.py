"""
Script to index documents into the retrieval system.
"""
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ingestion import DocumentIngestion
from src.retrieval import HybridRetriever
from src.config import settings
from loguru import logger
import argparse


def main():
    """Index documents from a directory."""
    parser = argparse.ArgumentParser(description="Index documents for TuniSpeak")
    parser.add_argument(
        "--input",
        type=str,
        default=settings.documents_path,
        help="Input directory containing documents"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=settings.index_path,
        help="Output directory for index"
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=settings.chunk_size,
        help="Chunk size for document splitting"
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=settings.chunk_overlap,
        help="Overlap between chunks"
    )
    
    args = parser.parse_args()
    
    logger.info("=" * 80)
    logger.info("TuniSpeak Document Indexing")
    logger.info("=" * 80)
    logger.info(f"Input directory: {args.input}")
    logger.info(f"Output directory: {args.output}")
    logger.info(f"Chunk size: {args.chunk_size}")
    logger.info(f"Chunk overlap: {args.chunk_overlap}")
    logger.info("=" * 80)
    
    # Check input directory
    if not os.path.exists(args.input):
        logger.error(f"Input directory not found: {args.input}")
        return 1
    
    # Initialize document processor
    logger.info("Initializing document processor...")
    doc_processor = DocumentIngestion(
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap
    )
    
    # Process documents
    logger.info("Processing documents...")
    documents = doc_processor.process_directory(args.input)
    
    if not documents:
        logger.error("No documents found or processed")
        return 1
    
    logger.info(f"Processed {len(documents)} documents")
    
    # Extract all chunks
    all_chunks = []
    for doc in documents:
        all_chunks.extend(doc.chunks)
    
    logger.info(f"Created {len(all_chunks)} chunks")
    
    # Initialize retriever
    logger.info("Initializing hybrid retriever...")
    retriever = HybridRetriever(embedding_model=settings.embedding_model)
    
    # Index documents
    logger.info("Indexing documents...")
    retriever.index_documents(all_chunks)
    
    # Create output directory
    os.makedirs(args.output, exist_ok=True)
    
    # Save index
    logger.info(f"Saving index to {args.output}...")
    retriever.save_index(args.output)
    
    logger.success("=" * 80)
    logger.success("Indexing completed successfully!")
    logger.success(f"Documents indexed: {len(documents)}")
    logger.success(f"Chunks created: {len(all_chunks)}")
    logger.success(f"Index saved to: {args.output}")
    logger.success("=" * 80)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
