import argparse
import asyncio
import sys

from app.agents.manager import plan_project_task


async def main():

    parser = argparse.ArgumentParser(
        description="AI Workforce - Project Planner"
    )

    parser.add_argument(
        "--project",
        required=True,
    )

    parser.add_argument(
        "--task",
        required=True,
    )

    parser.add_argument(
        "--profile",
        default=None,
        choices=[
            "economical",
            "balanced",
            "advanced",
        ],
    )

    args = parser.parse_args()

    try:

        execution = await plan_project_task(
            project_id=args.project,
            user_request=args.task,
            profile=args.profile,
        )

        print("\n========== RUN INFORMATION ==========\n")

        print("Run ID:", execution.run_id)

        print("Model:", execution.model)

        print("Profile:", execution.profile)

        print("Duration:", execution.duration_ms, "ms")

        print("LLM Requests:", execution.llm_requests)

        print("Input Tokens:", execution.input_tokens)

        print("Output Tokens:", execution.output_tokens)

        print("Total Tokens:", execution.total_tokens)

        print(
            "Usage Reported:",
            execution.usage_reported,
        )

        print("\n========== PROJECT PLAN ==========\n")

        print(
            execution.plan.model_dump_json(
                indent=2
            )
        )

    except Exception as exc:

        print(
            f"Workforce error: {type(exc).__name__}: {exc}",
            file=sys.stderr,
        )

        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())