import pytest

from app.services.project_context import (
    ProjectContextError,
    load_project_context,
)


def test_load_project_context(tmp_path):

    project_dir = tmp_path / "homelab"

    project_dir.mkdir()

    project_file = project_dir / "project.md"

    project_file.write_text(
        "# Homelab\nTest project",
        encoding="utf-8",
    )

    context = load_project_context(
        project_id="homelab",
        projects_dir=tmp_path,
    )

    assert context.project_id == "homelab"

    assert "Test project" in context.content


def test_invalid_project_id(tmp_path):

    with pytest.raises(ProjectContextError):

        load_project_context(
            project_id="../etc",
            projects_dir=tmp_path,
        )


def test_missing_project_documentation(tmp_path):

    (tmp_path / "homelab").mkdir()

    with pytest.raises(ProjectContextError):

        load_project_context(
            project_id="homelab",
            projects_dir=tmp_path,
        )