"""
Core configuration module.
Loads settings from environment variables and .env file.
Uses Pydantic Settings for automatic type validation.
"""

from pydantic import field_validator
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """
    Application settings class.
    Every field here can be overridden by an environment variable
    with the SAME NAME (case-insensitive).
    """
    # App metadata
    app_name: str = "Pharma Complaint AI"
    debug: bool = True
    
    # Database connection string
    # Format: postgresql+asyncpg://user:password@host:port/dbname
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/pharma_complaints"
    
    # Groq API key for LLM access
    groq_api_key: str = ""
    
    # CORS origins (frontend URL)
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    class Config:
        # Tells Pydantic to load variables from .env file
        env_file = ".env"
        env_file_encoding = "utf-8"

    @field_validator("debug", mode="before")
    @classmethod
    def parse_debug_flag(cls, value):
        """
        Accept either booleans or common environment string values.

        This keeps startup resilient when the host environment uses values like
        DEBUG=release or DEBUG=production instead of a strict true/false flag.
        """
        if isinstance(value, str):
            normalized = value.strip().lower()
            if normalized in {"1", "true", "yes", "on", "debug", "dev"}:
                return True
            if normalized in {"0", "false", "no", "off", "release", "production", "prod"}:
                return False
        return value


@lru_cache()
def get_settings() -> Settings:
    """
    Returns a cached Settings instance.
    WHY lru_cache? Creating a Settings object reads the .env file from disk.
    We don't want to do that on every request — caching it improves performance.
    """
    return Settings()


# Export settings instance for easy importing
settings = get_settings()
