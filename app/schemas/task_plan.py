from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


TaskPriority = Literal[
    "low",
    "medium",
    "high",
    "critical",
]

AgentRole = Literal[
    "research",
    "devops",
    "infrastructure",
    "network",
    "storage",
    "security",
    "sre",
    "qa",
    "documentation",
]


class PlannedTask(BaseModel):

    model_config = ConfigDict(extra="forbid")

    title: str = Field(
        min_length=5,
        max_length=120,
        description="Short and actionable task title",
    )

    description: str = Field(
        min_length=10,
        description="Detailed task description",
    )

    priority: TaskPriority

    suggested_role: AgentRole

    acceptance_criteria: list[str] = Field(
        min_length=1,
        max_length=8,
    )


class ProjectPlan(BaseModel):

    model_config = ConfigDict(extra="forbid")

    project_id: str

    objective: str

    summary: str

    tasks: list[PlannedTask] = Field(
        min_length=1,
        max_length=8,
    )

    assumptions: list[str] = Field(
        default_factory=list,
    )

    risks: list[str] = Field(
        default_factory=list,
    )

    open_questions: list[str] = Field(
        default_factory=list,
    )

    requires_human_input: bool = False