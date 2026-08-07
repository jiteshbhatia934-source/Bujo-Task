"""
Task Pydantic schemas — request validation and API response shapes.

Three schemas cover the full lifecycle of a Task resource:

    TaskCreate   — fields accepted when creating a task (POST /tasks)
    TaskUpdate   — fields accepted when updating a task (PATCH /tasks/{id})
    TaskResponse — fields returned to the client in API responses

Notes:
    - `status` is validated against a fixed Literal set for the API contract.
      Values use human-readable labels ("Pending", "In Progress", "Completed")
      that are independent of the underlying SQLAlchemy Enum values.

    - `priority` is validated against Literal ("Low", "Medium", "High").

    - The ORM model stores the assigned user as `assigned_user_id`, but the
      API exposes it as `user_id` for a cleaner client-facing contract.
      The `alias` parameter on TaskResponse handles this transparently.

    - `project_id` is required on create because every task must belong to
      an existing project.
"""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Reusable type aliases
# ---------------------------------------------------------------------------

# Status values exposed through the API (human-readable labels).
TaskStatusLiteral = Literal["Pending", "In Progress", "Completed"]

# Priority values exposed through the API.
TaskPriorityLiteral = Literal["Low", "Medium", "High"]


# ---------------------------------------------------------------------------
# TaskCreate — payload for POST /tasks
# ---------------------------------------------------------------------------

class TaskCreate(BaseModel):
    """
    Schema for creating a new task.

    Required fields:
        - title      — a short description of the work to be done
        - project_id — the project this task belongs to (must exist in the DB)

    Optional fields default to None or a sensible starting value when omitted.
    """

    title: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Short summary of the task",
        examples=["Write Q3 blog post"],
    )

    project_id: int = Field(
        ...,
        gt=0,
        description="ID of the project this task belongs to",
        examples=[1],
    )

    description: str | None = Field(
        default=None,
        description="Detailed notes or context for the task",
        examples=["Cover key metrics and OKRs from the Q3 review"],
    )

    status: TaskStatusLiteral = Field(
        default="Pending",
        description="Initial lifecycle state of the task",
    )

    priority: TaskPriorityLiteral = Field(
        default="Medium",
        description="Initial urgency/importance level",
    )

    due_date: date | None = Field(
        default=None,
        description="Optional deadline (YYYY-MM-DD), no time component",
        examples=["2026-09-30"],
    )

    # Exposed as `user_id` to the API client; maps to `assigned_user_id` on
    # the ORM model. Route handlers must read this field and set the right
    # column when persisting the record.
    user_id: int | None = Field(
        default=None,
        gt=0,
        description="ID of the user to assign this task to (optional)",
        examples=[3],
    )


# ---------------------------------------------------------------------------
# TaskUpdate — payload for PATCH /tasks/{id}
# ---------------------------------------------------------------------------

class TaskUpdate(BaseModel):
    """
    Schema for partially updating an existing task.

    Every field is optional — only provided fields are changed
    (standard PATCH semantics). Omitting a field leaves it unchanged.
    """

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=500,
        description="New task title (omit to leave unchanged)",
    )

    description: str | None = Field(
        default=None,
        description="New description (omit to leave unchanged)",
    )

    status: TaskStatusLiteral | None = Field(
        default=None,
        description="New lifecycle state (omit to leave unchanged)",
    )

    priority: TaskPriorityLiteral | None = Field(
        default=None,
        description="New priority level (omit to leave unchanged)",
    )

    due_date: date | None = Field(
        default=None,
        description="New deadline date, or null to clear it (omit to leave unchanged)",
    )

    project_id: int | None = Field(
        default=None,
        gt=0,
        description="Move task to a different project (omit to leave unchanged)",
    )

    user_id: int | None = Field(
        default=None,
        description="Re-assign to a different user, or null to unassign (omit to leave unchanged)",
    )


# ---------------------------------------------------------------------------
# TaskResponse — shape returned by all task endpoints
# ---------------------------------------------------------------------------

class TaskResponse(BaseModel):
    """
    Schema for task data returned in API responses.

    from_attributes=True enables Pydantic to read field values directly
    from SQLAlchemy ORM model attributes, allowing route handlers to return
    ORM instances without a manual conversion step.

    The ORM column is named `assigned_user_id`; the API exposes it as
    `user_id` via `validation_alias` so client code stays clean.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Auto-assigned primary key of the task")

    title: str = Field(description="Short summary of the task")

    description: str | None = Field(
        description="Detailed notes or context for the task"
    )

    status: str = Field(description="Current lifecycle state of the task")

    priority: str = Field(description="Current priority level of the task")

    due_date: date | None = Field(
        description="Optional deadline date for the task"
    )

    created_at: datetime = Field(
        description="UTC timestamp of when the task was created"
    )

    project_id: int = Field(
        description="ID of the project this task belongs to"
    )

    # The ORM column is `assigned_user_id`; we surface it as `user_id`.
    # `validation_alias` tells Pydantic which attribute to read from the ORM
    # object, while the field itself is serialised as `user_id` in JSON output.
    user_id: int | None = Field(
        validation_alias="assigned_user_id",
        description="ID of the user assigned to this task, if any",
    )
