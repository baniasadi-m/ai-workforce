import pytest

from pydantic import ValidationError

from app.schemas.task_plan import (
    ProjectPlan,
    PlannedTask,
)


def test_valid_project_plan():

    task = PlannedTask(
        title="Review infrastructure",
        description="Review current infrastructure architecture.",
        priority="high",
        suggested_role="infrastructure",
        acceptance_criteria=[
            "Infrastructure components are documented",
            "Known risks are identified",
        ],
    )

    plan = ProjectPlan(
        project_id="homelab",
        objective="Prepare infrastructure for Kubernetes",
        summary="Review the current lab infrastructure.",
        tasks=[task],
    )

    assert plan.project_id == "homelab"

    assert len(plan.tasks) == 1

    assert plan.tasks[0].priority == "high"


def test_invalid_priority():

    with pytest.raises(ValidationError):

        PlannedTask(
            title="Review infrastructure",
            description="Review current infrastructure architecture.",
            priority="urgent",
            suggested_role="infrastructure",
            acceptance_criteria=[
                "Architecture documented",
            ],
        )