import pytest

from app.core.config import Settings
from app.core.providers.factory import create_model_provider


def test_missing_api_key():

    settings = Settings(
        _env_file=None,
        default_provider="openai",
        openai_api_key=None,
    )

    with pytest.raises(
        RuntimeError,
        match="OPENAI_API_KEY",
    ):
        create_model_provider(settings)


def test_unsupported_provider():

    settings = Settings(
        _env_file=None,
        default_provider="unknown",
    )

    with pytest.raises(
        ValueError,
        match="Unsupported provider",
    ):
        create_model_provider(settings)
