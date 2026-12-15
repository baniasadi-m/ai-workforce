from app.core.config import Settings, PROJECT_ROOT


def test_default_configuration():

    settings = Settings(_env_file=None)

    assert settings.app_env == "development"

    assert settings.default_provider == "openai"

    assert settings.default_model_profile == "balanced"

    assert settings.max_agent_turns == 8

    assert settings.max_concurrent_runs == 1

    assert settings.models_registry_path == (
        PROJECT_ROOT / "configs" / "models.yaml"
    )