from agents import OpenAIProvider

from app.core.config import Settings, get_settings


def create_model_provider(
    settings: Settings | None = None,
) -> OpenAIProvider:

    config = settings or get_settings()

    if config.default_provider.lower() != "openai":
        raise ValueError(
            f"Unsupported provider: {config.default_provider}"
        )

    if config.openai_api_key is None:
        raise RuntimeError(
            "OPENAI_API_KEY is not configured."
        )

    return OpenAIProvider(
        api_key=config.openai_api_key.get_secret_value(),
        base_url=config.openai_base_url,
        use_responses=False,
        buffer_streamed_tool_calls=True,
    )