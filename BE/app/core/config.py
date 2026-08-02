"""
Application configuration using pydantic-settings.

All settings are loaded from environment variables or .env file.
Access via: `from app.core.config import get_settings`
"""

from typing import Any
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ─── Application ───
    APP_NAME: str = "RecoveryAI"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # ─── Server ───
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # ─── Auth ───
    API_KEY: str = "dev-secret-key"

    # ─── CORS ───
    ALLOWED_ORIGINS: Any = ["http://localhost:3000", "http://localhost:5173", "*"]

    # ─── Rate Limiting ───
    RATE_LIMIT: str = "100/minute"

    # ─── Logging ───
    LOG_LEVEL: str = "INFO"

    # ─── AI Agent Defaults ───
    DEFAULT_AGENT_TIMEOUT: float = 30.0
    DEFAULT_AGENT_RETRIES: int = 0

    # ─── MongoDB ───
    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DATABASE: str = "recovery_ai"

    # ─── OpenAI ───
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"

    # ─── Pinecone ───
    PINECONE_API_KEY: str = ""
    PINECONE_INDEX_NAME: str = "recovery-ai"

    # ─── File Storage ───
    UPLOAD_DIR: str = "uploads"

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"


@lru_cache()
def get_settings() -> Settings:
    """Cached singleton access to application settings."""
    return Settings()
