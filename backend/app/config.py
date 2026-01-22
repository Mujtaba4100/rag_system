"""
Configuration settings for the RAG system
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "GCS RAG Chatbot"
    DEBUG: bool = False
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/rag_chatbot"
    
    # Google Cloud
    GCP_PROJECT_ID: str = "your-project-id"
    GCP_LOCATION: str = "us-central1"
    GCS_BUCKET_NAME: str = "rag-chatbot-pdfs"  # Optional for demo
    GOOGLE_APPLICATION_CREDENTIALS: str = ""
    
    # Local Storage (for demo without GCS)
    USE_LOCAL_STORAGE: bool = True
    LOCAL_PDF_STORAGE_PATH: str = "./pdf_storage"
    
    # Google Gemini (Vertex AI)
    GEMINI_MODEL: str = "gemini-1.5-flash"
    EMBEDDING_MODEL: str = "text-embedding-004"
    
    # Optional: Google AI API Key (for non-Vertex AI usage)
    GOOGLE_API_KEY: str = ""
    
    # JWT Authentication
    SECRET_KEY: str = "your-super-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "https://*.run.app",
    ]
    
    # RAG Settings
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    TOP_K_RESULTS: int = 5
    
    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'
        extra = "allow"


settings = Settings()