import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    APP_NAME: str = "Indian Citizen Legal Rights Assistant"
    APP_ENV: str = "development"
    DEBUG: bool = True
    
    # Paths
    BASE_PATH: Path = BASE_DIR
    DATA_PATH: Path = BASE_DIR / "data"
    RAW_DATA_PATH: Path = BASE_DIR / "data" / "raw"
    PROCESSED_DATA_PATH: Path = BASE_DIR / "data" / "processed"
    INDEX_PATH: Path = BASE_DIR / "data" / "indexes"
    
    # Database
    DATABASE_URL: str = "sqlite:///./legal_rights.db"
    
    # Retrieval & Search weights
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    BM25_WEIGHT: float = 0.5
    DENSE_WEIGHT: float = 0.5
    BM25_TOP_K: int = 10
    DENSE_TOP_K: int = 10
    HYBRID_TOP_K: int = 10
    RERANK_TOP_K: int = 5
    MIN_RETRIEVAL_SCORE: float = 0.30
    
    # Safety
    ENABLE_PII_GUARD: bool = True
    ENABLE_PROMPT_INJECTION_GUARD: bool = True
    
    # LLM
    LLM_MODEL: str = "gemini-1.5-pro"
    LLM_API_KEY: str = ""
    
    class Config:
        env_file = ".env"
        extra = "allow"

settings = Settings()
