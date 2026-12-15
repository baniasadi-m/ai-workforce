import pytest

from app.core.config import Settings
from app.core.model_router import (
    ModelRouter,
    ModelRoutingError,
)


REGISTRY = """
providers:

  openai:
    enabled: true
    type: openai_compatible
    service: hormouz
    api_mode: chat_completions

    profiles:
      economical:
        model: deepseek/deepseek-v4.1-flash
        enabled: true

      balanced:
        model: deepseek/deepseek-v4.1-flash
        enabled: true

      advanced:
        model: deepseek/deepseek-v4-pro
        enabled: false

  anthropic:
    enabled: false
    profiles: {}

  google:
    enabled: false
    profiles: {}
"""


@pytest.fixture
def router(tmp_path):

    registry_path = tmp_path / "models.yaml"

    registry_path.write_text(
        REGISTRY,
        encoding="utf-8",
    )

    settings = Settings(
        _env_file=None,
        default_provider="openai",
        default_model_profile="balanced",
        models_registry_path=registry_path,
    )

    return ModelRouter(settings)


def test_select_balanced_model(router):

    selection = router.select()

    assert selection.provider == "openai"

    assert selection.profile == "balanced"

    assert selection.model == "deepseek/deepseek-v4.1-flash"

    assert selection.service == "hormouz"


def test_select_economical_model(router):

    selection = router.select(
        profile="economical"
    )

    assert selection.model == "deepseek/deepseek-v4.1-flash"


def test_disabled_profile(router):

    with pytest.raises(
        ModelRoutingError,
        match="Profile is disabled",
    ):

        router.select(
            profile="advanced"
        )


def test_disabled_provider(router):

    with pytest.raises(
        ModelRoutingError,
        match="Provider is disabled",
    ):

        router.select(
            provider="anthropic"
        )


def test_unknown_profile(router):

    with pytest.raises(
        ModelRoutingError,
        match="Profile not found",
    ):

        router.select(
            profile="unknown"
        )