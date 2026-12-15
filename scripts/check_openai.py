from agents import (
    Agent,
    RunConfig,
    Runner,
    set_tracing_disabled,
)

from app.core.config import get_settings
from app.core.model_router import ModelRouter
from app.core.providers.factory import create_model_provider

import asyncio


async def main():

    settings = get_settings()

    router = ModelRouter(settings)

    selection = router.select()

    provider = create_model_provider(settings)

    set_tracing_disabled(True)

    agent = Agent(
        name="Workforce Connection Test",
        instructions=(
            "You are a connection testing agent. "
            "Reply briefly and confirm the API connection."
        ),
        model=selection.model,
    )

    result = await Runner.run(
        agent,
        "Reply exactly: AI Workforce Model Router successful.",
        run_config=RunConfig(
            model_provider=provider,
        ),
    )

    print("\n--- MODEL ROUTING ---")

    print("Provider:", selection.provider)
    print("Service:", selection.service)
    print("Profile:", selection.profile)
    print("Model:", selection.model)

    print("\n--- RESPONSE ---")

    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())