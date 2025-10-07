from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with validation and production-ready defaults.

    Follows Python Rule 6.1: Load config with pydantic-settings
    Follows Python Rule 6.3: Validate configuration on startup
    """

    # Environment
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = Field(default=False, description="Enable debug mode")

    # API Configuration
    HOST: str = Field(default="0.0.0.0", description="API host")
    PORT: int = Field(default=8000, description="API port")
    WORKERS: int = Field(default=1, description="Number of workers")

    # Security
    SECRET_KEY: str = Field(min_length=32, description="Secret key for security")
    ALLOWED_ORIGINS: list[str] = Field(
        default=["http://localhost:3000"], description="CORS allowed origins"
    )

    # LLM Providers - Required in production
    OPENAI_API_KEY: str | None = Field(default=None, description="OpenAI API key")
    ANTHROPIC_API_KEY: str | None = Field(default=None, description="Anthropic API key")
    GOOGLE_API_KEY: str | None = Field(default=None, description="Google API key")

    LLM_PROVIDER: Literal["openai", "anthropic", "google"] = Field(
        default="openai", description="Default LLM provider"
    )

    # Model Configuration
    OPENAI_MODEL: str = Field(default="gpt-4o-mini", description="OpenAI model")
    ANTHROPIC_MODEL: str = Field(
        default="claude-3-5-sonnet-latest", description="Anthropic model"
    )
    GOOGLE_MODEL: str = Field(default="gemini-1.5-pro", description="Google model")

    # RAG Configuration
    EMBEDDINGS_MODEL: str = Field(
        default="text-embedding-3-large", description="Embeddings model"
    )

    # ChromaDB Configuration
    CHROMA_HOST: str = Field(default="localhost", description="ChromaDB host")
    CHROMA_PORT: int = Field(default=8001, description="ChromaDB port")
    CHROMA_USE_LOCAL: bool = Field(
        default=False, description="Use local ChromaDB (True) or client mode (False)"
    )
    VECTORSTORE_PATH: Path = Field(
        default=Path("./vectorstore"),
        description="Vector store path (for local mode only)",
    )

    # Database Configuration
    SQLITE_PATH: Path = Field(
        default=Path("./ai-agent.db"), description="SQLite database path"
    )

    # Request Limits
    RATE_LIMIT: str = Field(
        default="100/minute", description="Rate limit for API requests"
    )
    MAX_REQUEST_SIZE: int = Field(
        default=10 * 1024 * 1024, description="Maximum request size in bytes"  # 10MB
    )

    # Timeouts
    REQUEST_TIMEOUT: int = Field(
        default=300, description="Request timeout in seconds"  # 5 minutes
    )
    LLM_TIMEOUT: int = Field(
        default=120, description="LLM request timeout in seconds"  # 2 minutes
    )

    # Logging
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO", description="Logging level"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=True,
    )

    @field_validator("VECTORSTORE_PATH", "SQLITE_PATH")
    @classmethod
    def create_directories(cls, v: Path) -> Path:
        """Create parent directories if they don't exist."""
        v.parent.mkdir(parents=True, exist_ok=True)
        return v

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str | None) -> str:
        """Generate a secret key if not provided in development."""
        if not v:
            if cls.model_fields["ENVIRONMENT"].default == "production":
                raise ValueError("SECRET_KEY is required in production")
            # Generate a development key
            import secrets

            return secrets.token_urlsafe(32)
        return v

    def validate_llm_config(self) -> None:
        """Validate LLM configuration based on selected provider.

        Follows Python Rule 6.3: Validate configuration on startup, abort if invalid
        """
        if self.LLM_PROVIDER == "openai" and not self.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required when using OpenAI provider")
        elif self.LLM_PROVIDER == "anthropic" and not self.ANTHROPIC_API_KEY:
            raise ValueError(
                "ANTHROPIC_API_KEY is required when using Anthropic provider"
            )
        elif self.LLM_PROVIDER == "google" and not self.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is required when using Google provider")

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.ENVIRONMENT == "production"

    @property
    def database_url(self) -> str:
        """Get SQLite database URL."""
        return f"sqlite:///{self.SQLITE_PATH}"

    @property
    def chroma_url(self) -> str:
        """Get ChromaDB client URL."""
        return f"http://{self.CHROMA_HOST}:{self.CHROMA_PORT}"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance.

    Follows Python Rule 6.1: Configuration loaded once and cached
    """
    settings = Settings(
        SECRET_KEY="dev_auto_generated_change_in_production_min_32_chars_secure"
    )
    # Validate on startup
    settings.validate_llm_config()
    return settings


# Global settings instance
settings = get_settings()
