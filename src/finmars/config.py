from __future__ import annotations

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/finmars_dev"

    # Temporal
    temporal_host: str = "localhost:7233"
    temporal_namespace: str = "default"

    # Keycloak
    keycloak_url: str = "http://localhost:8080"
    keycloak_realm: str = "finmars"
    keycloak_client_id: str = "finmars-api"

    # Dolt (metadata store)
    dolt_host: str = "localhost"
    dolt_port: int = 3306
    dolt_database: str = "finmars_meta"

    # App
    debug: bool = False
    log_level: str = "INFO"

    model_config = {"env_prefix": "FINMARS_", "env_file": ".env"}
