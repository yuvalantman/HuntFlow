"""Application settings read from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import Annotated

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration. Holds no secrets."""

    model_config = SettingsConfigDict(
        env_prefix="HUNTFLOW_", env_file=".env", extra="ignore"
    )

    db_path: Path = Path("huntflow.db")
    base_url: str = "http://localhost:8000"
    allowed_hosts: Annotated[list[str], NoDecode] = ["localhost", "127.0.0.1"]

    @field_validator("allowed_hosts", mode="before")
    @classmethod
    def split_hosts(cls, value: object) -> object:
        """Accept a comma-separated string such as `localhost,127.0.0.1`."""
        if isinstance(value, str) and not value.lstrip().startswith("["):
            return [h.strip() for h in value.split(",") if h.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    """Return the cached settings."""
    return Settings()
