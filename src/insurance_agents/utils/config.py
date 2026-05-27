"""Centralized configuration via pydantic-settings."""
from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings loaded from environment / .env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str | None = None
    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    vector_store_path: str = "./.vectorstore"
    mlflow_tracking_uri: str = "./mlruns"

    log_level: str = "INFO"
    fraud_threshold: float = Field(0.7, ge=0.0, le=1.0)


settings = Settings()
