"""
Task Pydantic schemas — request validation and API response shapes.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


TaskStatusLiteral = Literal["Pending", "In Progress", "Completed", "todo", "in_progress", "done"]
TaskPriorityLiteral = Literal["Low", "Medium", "High", "low", "medium", "high", "urgent"]


class TaskCreate(BaseModel):
    title: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Short summary of the task",
    )

    project_id: int = Field(
        ...,
        gt=0,
        description="ID of the project this task belongs to",
    )

    description: str | None = Field(
        default=None,
    )

    status: TaskStatusLiteral = Field(
        default="Pending",
    )

    priority: TaskPriorityLiteral = Field(
        default="Medium",
    )

    due_date: str | None = Field(
        default=None,
        description="Raw text due date phrase (e.g. 'next friday' or '2026-09-30')",
    )

    user_id: int | None = Field(
        default=None,
        gt=0,
    )

    @field_validator("title")
    @classmethod
    def validate_title_not_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Task title cannot be blank or whitespace only")
        return v.strip()


class TaskUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=500,
    )

    description: str | None = Field(
        default=None,
    )

    status: TaskStatusLiteral | None = Field(
        default=None,
    )

    priority: TaskPriorityLiteral | None = Field(
        default=None,
    )

    due_date: str | None = Field(
        default=None,
    )

    project_id: int | None = Field(
        default=None,
        gt=0,
    )

    user_id: int | None = Field(
        default=None,
    )

    @field_validator("title")
    @classmethod
    def validate_title_not_blank_optional(cls, v: str | None) -> str | None:
        if v is not None and (not v or not v.strip()):
            raise ValueError("Task title cannot be blank or whitespace only")
        return v.strip() if v is not None else None


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Auto-assigned primary key")
    title: str = Field(description="Short summary")
    description: str | None = Field(default=None)
    status: str = Field(description="Current status")
    priority: str = Field(description="Current priority")
    due_date: str | None = Field(default=None)
    created_at: datetime = Field(description="UTC creation timestamp")
    project_id: int = Field(description="Project ID")
    user_id: int | None = Field(
        default=None,
        validation_alias="assigned_user_id",
    )
