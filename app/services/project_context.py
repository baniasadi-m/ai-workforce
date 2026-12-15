import re
from dataclasses import dataclass
from pathlib import Path


class ProjectContextError(Exception):
    pass


@dataclass(frozen=True)
class ProjectContext:

    project_id: str

    content: str

    source: Path


def load_project_context(
    project_id: str,
    projects_dir: Path,
) -> ProjectContext:

    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,49}", project_id):
        raise ProjectContextError(
            f"Invalid project ID: {project_id}"
        )

    root = projects_dir.resolve()

    project_dir = (root / project_id).resolve()

    if not project_dir.is_relative_to(root):
        raise ProjectContextError(
            "Invalid project directory."
        )

    project_file = project_dir / "project.md"

    if not project_file.is_file():
        raise ProjectContextError(
            f"Project documentation not found: {project_file}"
        )

    content = project_file.read_text(
        encoding="utf-8"
    )

    if not content.strip():
        raise ProjectContextError(
            f"Project documentation is empty: {project_id}"
        )

    # Limit the amount of context sent to the LLM.
    content = content[:12000]

    return ProjectContext(
        project_id=project_id,
        content=content,
        source=project_file,
    )