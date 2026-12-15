import asyncio
import json

from typing import Optional

import typer

from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from app.core.config import get_settings
from app.core.model_registry import load_model_registry
from app.core.model_router import ModelRouter
from app.agents.manager import plan_project_task
from app.storage.run_store import RunStore


console = Console()

app = typer.Typer(
    name="workforce",
    help="Personal AI DevOps Workforce",
    no_args_is_help=True,
)

projects_app = typer.Typer(
    help="Manage Workforce projects",
    no_args_is_help=True,
)

app.add_typer(
    projects_app,
    name="projects",
)


def get_run_store():

    settings = get_settings()

    return RunStore(
        settings.database_path
    )


# --------------------------------------------------
# DOCTOR
# --------------------------------------------------

@app.command()
def doctor():

    """
    Check local Workforce configuration.
    Does not make an API request.
    """

    settings = get_settings()

    table = Table(
        title="AI Workforce Health Check"
    )

    table.add_column("Component")
    table.add_column("Status")

    failures = 0

    def add_check(name, successful, detail):

        nonlocal failures

        status = (
            "[green]OK[/green]"
            if successful
            else "[red]FAILED[/red]"
        )

        table.add_row(name, f"{status} - {detail}")

        if not successful:
            failures += 1

    add_check(
        "Environment",
        settings.app_env == "development",
        settings.app_env,
    )

    add_check(
        "API Key",
        settings.openai_api_key is not None,
        "Configured" if settings.openai_api_key else "Missing",
    )

    add_check(
        "API Base URL",
        bool(settings.openai_base_url),
        settings.openai_base_url or "Missing",
    )

    add_check(
        "Project Directory",
        settings.projects_dir.is_dir(),
        str(settings.projects_dir),
    )

    add_check(
        "Model Registry",
        settings.models_registry_path.is_file(),
        str(settings.models_registry_path),
    )

    try:

        router = ModelRouter(settings)

        selection = router.select()

        add_check(
            "Default Model",
            True,
            selection.model,
        )

    except Exception as exc:

        add_check(
            "Default Model",
            False,
            str(exc),
        )

    add_check(
        "Database Directory",
        settings.database_path.parent.is_dir(),
        str(settings.database_path.parent),
    )

    console.print(table)

    if failures:

        console.print(
            f"\n[red]{failures} checks failed.[/red]"
        )

        raise typer.Exit(code=1)

    console.print(
        "\n[green]Workforce configuration is healthy.[/green]"
    )


# --------------------------------------------------
# MODELS
# --------------------------------------------------

@app.command()
def models():

    """
    Show configured providers and models.
    """

    settings = get_settings()

    registry = load_model_registry(
        settings.models_registry_path
    )

    table = Table(
        title="Model Registry"
    )

    table.add_column("Provider")
    table.add_column("Profile")
    table.add_column("Model")
    table.add_column("Status")

    for provider_name, provider in registry.providers.items():

        for profile_name, profile in provider.profiles.items():

            enabled = provider.enabled and profile.enabled

            status = (
                "[green]Enabled[/green]"
                if enabled
                else "[yellow]Disabled[/yellow]"
            )

            table.add_row(
                provider_name,
                profile_name,
                profile.model,
                status,
            )

    console.print(table)

    console.print(
        f"\nDefault provider: {settings.default_provider}"
    )

    console.print(
        f"Default profile: {settings.default_model_profile}"
    )


# --------------------------------------------------
# PROJECTS
# --------------------------------------------------

@projects_app.command("list")
def list_projects():

    """
    List registered projects.
    """

    settings = get_settings()

    root = settings.projects_dir

    if not root.is_dir():

        console.print(
            "[red]Projects directory not found.[/red]"
        )

        raise typer.Exit(code=1)

    table = Table(
        title="Registered Projects"
    )

    table.add_column("Project ID")
    table.add_column("Documentation")
    table.add_column("Path")

    for directory in sorted(root.iterdir()):

        if not directory.is_dir():
            continue

        project_file = directory / "project.md"

        documentation = (
            "[green]Available[/green]"
            if project_file.is_file()
            else "[yellow]Missing[/yellow]"
        )

        table.add_row(
            directory.name,
            documentation,
            str(directory),
        )

    console.print(table)


# --------------------------------------------------
# RUN
# --------------------------------------------------

@app.command()
def run(
    project: str = typer.Option(
        ...,
        "--project",
        "-p",
        help="Project ID",
    ),

    task: str = typer.Option(
        ...,
        "--task",
        "-t",
        help="Task description",
    ),

    profile: Optional[str] = typer.Option(
        None,
        "--profile",
        help="Model profile",
    ),
):

    """
    Submit a task to Manager Agent.
    """

    console.print(
        Panel(
            f"Project: {project}\n"
            f"Task: {task}\n"
            f"Profile: {profile or 'default'}",
            title="Workforce Execution",
        )
    )

    try:

        execution = asyncio.run(
            plan_project_task(
                project_id=project,
                user_request=task,
                profile=profile,
            )
        )

        console.print(
            "\n[green]Execution completed.[/green]"
        )

        table = Table(
            title="Run Information"
        )

        table.add_column("Field")
        table.add_column("Value")

        table.add_row("Run ID", execution.run_id)
        table.add_row("Model", execution.model)
        table.add_row("Profile", execution.profile)

        table.add_row(
            "Duration",
            f"{execution.duration_ms} ms",
        )

        table.add_row(
            "Input Tokens",
            str(execution.input_tokens),
        )

        table.add_row(
            "Output Tokens",
            str(execution.output_tokens),
        )

        table.add_row(
            "Total Tokens",
            str(execution.total_tokens),
        )

        console.print(table)

        console.print(
            Panel(
                execution.plan.model_dump_json(
                    indent=2
                ),
                title="Project Plan",
            )
        )

    except KeyboardInterrupt:

        console.print(
            "\n[yellow]Execution interrupted.[/yellow]"
        )

        raise typer.Exit(code=130)

    except Exception as exc:

        console.print(
            f"\n[red]Execution failed: "
            f"{type(exc).__name__}: {exc}[/red]"
        )

        raise typer.Exit(code=1)


# --------------------------------------------------
# HISTORY
# --------------------------------------------------

@app.command()
def history(
    limit: int = typer.Option(
        10,
        "--limit",
        "-n",
        min=1,
        max=100,
    ),

    project: Optional[str] = typer.Option(
        None,
        "--project",
        "-p",
    ),
):

    """
    Show execution history.
    """

    store = get_run_store()

    runs = store.list_runs(
        limit=limit,
        project_id=project,
    )

    table = Table(
        title="Workforce Execution History"
    )

    table.add_column("Run ID")
    table.add_column("Project")
    table.add_column("Status")
    table.add_column("Model")
    table.add_column("Duration")
    table.add_column("Tokens")

    for item in runs:

        status = item["status"]

        status_color = (
            "green"
            if status == "SUCCEEDED"
            else "red" if status == "FAILED"
            else "yellow"
        )

        table.add_row(
            item["run_id"][:8],
            item["project_id"],
            f"[{status_color}]{status}[/{status_color}]",
            item["model"],
            (
                f"{item['duration_ms']} ms"
                if item["duration_ms"] is not None
                else "-"
            ),
            str(item["total_tokens"]),
        )

    console.print(table)

    if not runs:

        console.print(
            "[yellow]No execution history found.[/yellow]"
        )


# --------------------------------------------------
# SHOW
# --------------------------------------------------

@app.command()
def show(
    run_id: str = typer.Argument(
        ...,
        help="Run ID",
    ),
):

    """
    Show details of a specific execution.
    """

    store = get_run_store()

    record = store.get_run(run_id)

    if record is None:

        console.print(
            "[red]Run not found.[/red]"
        )

        raise typer.Exit(code=1)

    result = record.get("result")

    record.pop("result_json", None)
    record.pop("result", None)

    console.print(
        Panel(
            json.dumps(
                record,
                indent=2,
                ensure_ascii=False,
            ),
            title="Run Details",
        )
    )

    if result:

        console.print(
            Panel(
                json.dumps(
                    result,
                    indent=2,
                    ensure_ascii=False,
                ),
                title="Execution Result",
            )
        )

    if record["status"] == "FAILED":

        console.print(
            f"[red]Error: {record.get('error_message')}[/red]"
        )


if __name__ == "__main__":

    app()