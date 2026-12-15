from functools import lru_cache
from pathlib import Path


from typing import Literal

from dotenv import load_dotenv
from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


# Load environment variables for external SDKs.

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(ENV_FILE)


class Settings(BaseSettings):

    app_env: Literal[
        "development",
        "testing",
        "production"
    ] = "development"

    log_level: Literal[
        "DEBUG",
        "INFO",
        "WARNING",
        "ERROR"
    ] = "INFO"

    default_provider: str = "openai"

    default_model_profile: str = "balanced"

    models_registry_path: Path = PROJECT_ROOT / "configs/models.yaml"
    
    openai_base_url: str | None = None

    openai_use_responses: bool = True
    
    openai_api_key: SecretStr | None = None

    max_agent_turns: int = 8

    max_concurrent_runs: int = 1

    projects_dir: Path = PROJECT_ROOT / "projects"

    database_path: Path = PROJECT_ROOT / "data/workforce.sqlite3"
    
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    @field_validator("openai_api_key", mode="before")
    @classmethod
    def empty_key_to_none(cls, value):
        if value == "":
            return None
        return value
    @field_validator(
        "projects_dir",
        "database_path",
        "models_registry_path",
        mode="before",
    )
    @classmethod
    def resolve_project_paths(cls, value):

        path = Path(value)

        if not path.is_absolute():
            return PROJECT_ROOT / path

        return path

@lru_cache
def get_settings() -> Settings:
    return Settings()
