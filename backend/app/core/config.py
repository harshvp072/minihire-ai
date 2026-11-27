"""
Central application configuration.
All settings are loaded from environment variables or .env file.
Never hardcode secrets or model names here.
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment / .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = False
    app_name: str = "MiniHire AI"
    app_version: str = "1.0.0"

    # Database — Supabase PostgreSQL
    # Format: postgresql+psycopg2://postgres:[PASSWORD]@db.[PROJECT_REF].supabase.co:5432/postgres
    database_url: str = "postgresql+psycopg2://postgres:password@localhost:5432/minihire"

    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    # Google Gemini
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.5-flash"

    # Supabase
    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_jwt_secret: str = ""  # Project Settings → API → JWT Settings → JWT Secret

    # Embedding
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim: int = 384  # all-MiniLM-L6-v2 output dimension

    # File upload
    max_upload_size_mb: int = 5

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    # Logging
    log_level: str = "INFO"

    # Recommendation defaults
    top_k_recommendations: int = 10
    faiss_search_k: int = 20  # over-fetch before ranking

    # Scoring weights
    weight_semantic: float = 0.50
    weight_required_skills: float = 0.35
    weight_preferred_skills: float = 0.15


@lru_cache()
def get_settings() -> Settings:
    """Return cached Settings singleton."""
    return Settings()
