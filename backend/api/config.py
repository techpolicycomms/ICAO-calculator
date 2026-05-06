"""Application settings, parsed from env via pydantic-settings."""
from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="ICEC_", case_sensitive=False)

    env: str = Field(default="development", description="development | staging | production")
    database_url: str = Field(
        default="postgresql+psycopg://icec:icec@postgres:5432/icec",
        validation_alias="DATABASE_URL",
    )
    redis_url: str = Field(default="redis://redis:6379/0", validation_alias="REDIS_URL")
    secret_key: str = Field(
        default="dev-secret-change-me",
        validation_alias="SECRET_KEY",
        description="HS256 signing key for JWTs. Set in production.",
    )
    jwt_algorithm: str = "HS256"
    jwt_expiry_minutes: int = 60 * 24
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    icec_default_version: str = "6.0"
    rate_limit_default: str = "120/minute"


@lru_cache
def get_settings() -> Settings:
    return Settings()
