from typing import Literal

from pydantic import BaseModel, Field


class ModelProfileConfig(BaseModel):

    model: str

    enabled: bool = True


class ProviderConfig(BaseModel):

    enabled: bool = False

    type: Literal["openai_compatible"] | None = None

    service: str | None = None

    base_url_env: str | None = None

    api_key_env: str | None = None

    api_mode: Literal[
        "chat_completions",
        "responses",
    ] | None = None

    profiles: dict[str, ModelProfileConfig] = Field(
        default_factory=dict
    )


class ModelRegistryConfig(BaseModel):

    providers: dict[str, ProviderConfig]
    