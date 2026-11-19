# =============================================================================
#  Filename: app/core/config.py
#
#  Short Description: Application settings loaded from YAML and environment variables.
#
#  Creation date: 2026-11-18
#  Author: Shubhagam.Gupta
# =============================================================================

"""Application configuration schema and loader."""

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Immutable application settings container."""

    model_config = SettingsConfigDict(
        strict=True,
        extra="ignore",
        env_file=".env",
        env_file_encoding="utf-8",
    )

    app_name: str = Field(default="TravelGenie")
    version: str = Field(default="0.1.0")
    environment: str = Field(default="development")
    debug: bool = Field(default=True)

    host: str = Field(default="0.0.0.0")  # nosec B104
    port: int = Field(default=8000)
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])

    jwt_algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=60)
    secret_key: str = Field(default="dev_insecure_secret_key_change_in_prod")

    database_path: str = Field(default="data/travelgenie_memory.db")
    cache_dir: str = Field(default=".travel_cache")
    embedding_model: str = Field(default="BAAI/bge-small-en-v1.5")

    max_history_turns: int = Field(default=15)
    top_k_memories: int = Field(default=3)
    cache_ttl_seconds: int = Field(default=3600)

    sv_api_base: str = Field(default="http://localhost:8000/v1")
    sv_model: str = Field(default="openai/gpt-oss-20b")
    sv_strong_model: str = Field(default="openai/gpt-oss-120b")
    sv_api_key: str = Field(default="mock-api-key")


def _load_yaml_config(config_path: Path) -> dict[str, Any]:
    """Helper to safely read YAML configuration file.

    Args:
        config_path: Path to the YAML file.

    Returns:
        Flattened or standard dictionary from YAML.
    """
    if not config_path.is_file():
        return {}
    with open(config_path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data or {}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Returns the singleton Settings instance cached in memory.

    Returns:
        Populated Settings object.
    """
    yaml_file = Path("configs/app_config.yaml")
    yaml_data = _load_yaml_config(yaml_file)

    if not yaml_data:
        return Settings()

    app_sec = yaml_data.get("app", {})
    srv_sec = yaml_data.get("server", {})
    sec_sec = yaml_data.get("security", {})
    stg_sec = yaml_data.get("storage", {})
    agt_sec = yaml_data.get("agent", {})
    llm_sec = yaml_data.get("llm", {})

    return Settings(
        app_name=app_sec.get("name", "TravelGenie"),
        version=app_sec.get("version", "0.1.0"),
        environment=app_sec.get("environment", "development"),
        debug=app_sec.get("debug", True),
        host=srv_sec.get("host", "0.0.0.0"),  # nosec
        port=srv_sec.get("port", 8000),
        cors_origins=srv_sec.get("cors_origins", ["*"]),
        jwt_algorithm=sec_sec.get("jwt_algorithm", "HS256"),
        access_token_expire_minutes=sec_sec.get("access_token_expire_minutes", 60),
        secret_key=sec_sec.get("secret_key", "dev_secret"),
        database_path=stg_sec.get("database_path", "data/travelgenie_memory.db"),
        cache_dir=stg_sec.get("cache_dir", ".travel_cache"),
        embedding_model=stg_sec.get("embedding_model", "BAAI/bge-small-en-v1.5"),
        max_history_turns=agt_sec.get("max_history_turns", 15),
        top_k_memories=agt_sec.get("top_k_memories", 3),
        cache_ttl_seconds=agt_sec.get("cache_ttl_seconds", 3600),
        sv_api_base=llm_sec.get("api_base", "http://localhost:8000/v1"),
        sv_model=llm_sec.get("model", "openai/gpt-oss-20b"),
        sv_strong_model=llm_sec.get("strong_model", "openai/gpt-oss-120b"),
        sv_api_key=llm_sec.get("api_key", "mock-api-key"),
    )
