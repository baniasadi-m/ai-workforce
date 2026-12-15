from dataclasses import dataclass

from app.core.config import Settings, get_settings
from app.core.model_registry import (
    ModelRegistryError,
    load_model_registry,
)


class ModelRoutingError(Exception):
    pass


@dataclass(frozen=True)
class ModelSelection:

    provider: str

    profile: str

    model: str

    service: str | None

    api_mode: str | None


class ModelRouter:

    def __init__(
        self,
        settings: Settings | None = None,
    ):

        self.settings = settings or get_settings()

        self.registry = load_model_registry(
            self.settings.models_registry_path
        )

    def select(
        self,
        profile: str | None = None,
        provider: str | None = None,
    ) -> ModelSelection:

        provider_name = (
            provider or self.settings.default_provider
        ).lower()

        profile_name = (
            profile or self.settings.default_model_profile
        ).lower()

        provider_config = self.registry.providers.get(
            provider_name
        )

        if provider_config is None:
            raise ModelRoutingError(
                f"Provider not found: {provider_name}"
            )

        if not provider_config.enabled:
            raise ModelRoutingError(
                f"Provider is disabled: {provider_name}"
            )

        profile_config = provider_config.profiles.get(
            profile_name
        )

        if profile_config is None:
            raise ModelRoutingError(
                f"Profile not found: {profile_name}"
            )

        if not profile_config.enabled:
            raise ModelRoutingError(
                f"Profile is disabled: {profile_name}"
            )

        return ModelSelection(
            provider=provider_name,
            profile=profile_name,
            model=profile_config.model,
            service=provider_config.service,
            api_mode=provider_config.api_mode,
        )