"""Typed settings loaded from the process environment and local .env file."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings using the AURA_ environment-variable prefix."""

    model_config = SettingsConfigDict(
        case_sensitive=False,
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="AURA_",
        extra="ignore",
        frozen=True,
    )

    environment: Literal["development", "staging", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "aura"
    db_user: str = "aura"
    db_password: SecretStr = SecretStr("")


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings instance."""

    return Settings()
