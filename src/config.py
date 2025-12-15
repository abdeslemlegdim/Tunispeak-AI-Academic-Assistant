"""
Configuration settings for TuniSpeak application.
"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_debug: bool = True
    frontend_url: str = "http://localhost:8000"
    
    # OpenAI Configuration
    openai_api_key: str = "VOTRE_CLE_API_ICI"  # Remplacez par votre vraie clé API
    openai_model: str = "gpt-3.5-turbo"
    
    # Embeddings Model
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
    
    # Retrieval Configuration
    top_k_retrieval: int = 10
    top_k_rerank: int = 3
    chunk_size: int = 512
    chunk_overlap: int = 50
    
    # Language Detection
    supported_languages: str = "fr,ar,tn"  # Comma-separated string
    default_language: str = "fr"
    
    # Data Paths
    documents_path: str = "./data/documents"
    index_path: str = "./data/index"
    faq_path: str = "./data/faq"
    
    # Database
    database_url: str = "sqlite:///./tunispeak.db"
    
    # Security
    secret_key: str = "change_me_in_production"
    access_token_expire_minutes: int = 30
    
    # Stripe
    stripe_secret_key: str = ""
    stripe_public_key: str = ""
    stripe_webhook_secret: str = ""
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "./logs/tunispeak.log"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    def get_supported_languages(self) -> List[str]:
        """Get supported languages as a list."""
        return self.supported_languages.split(",")


# Global settings instance
settings = Settings()
