"""
Statistics routes — aggregated application statistics endpoint.

Base path (set in router.py): /api/v1/statistics

Endpoints
---------
GET /   Return a full statistics snapshot of users, projects, and tasks.

All database aggregation lives in app.services.statistics_service.
This module only handles HTTP concerns.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database import get_db
from app.services.statistics_service import get_statistics

# ---------------------------------------------------------------------------
# Response schema
# ---------------------------------------------------------------------------

class TasksPerProjectItem(BaseModel):
    """Task count breakdown for a single project."""
    project_id: int = Field(description="Project primary key")
    project_name: str = Field(description="Project display name")
    task_count: int = Field(description="Number of tasks in this project")


class TasksPerUserItem(BaseModel):
    """Task count breakdown for a single user (or unassigned)."""
    user_id: int | None = Field(description="User primary key, null for unassigned tasks")
    user_name: str = Field(description="User display name, or 'Unassigned'")
    task_count: int = Field(description="Number of tasks assigned to this user")


class StatisticsResponse(BaseModel):
    """Full statistics payload returned by GET /api/v1/statistics."""

    total_users: int = Field(description="Total number of registered users")
    total_projects: int = Field(description="Total number of projects")
    total_tasks: int = Field(description="Total number of tasks across all projects")
    pending: int = Field(description="Number of tasks with status 'todo' (not yet started)")
    in_progress: int = Field(description="Number of tasks actively in progress")
    completed: int = Field(description="Number of tasks marked as done")
    completion_percentage: float = Field(
        description="Percentage of tasks completed (completed / total × 100), rounded to 2 dp"
    )
    tasks_per_project: list[TasksPerProjectItem] = Field(
        description="Task count breakdown per project"
    )
    tasks_per_user: list[TasksPerUserItem] = Field(
        description="Task count breakdown per assigned user (unassigned tasks listed last)"
    )


# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

router = APIRouter(
    prefix="/statistics",
    tags=["Statistics"],
)


# ---------------------------------------------------------------------------
# GET / — return full statistics
# ---------------------------------------------------------------------------

@router.get(
    "/",
    response_model=StatisticsResponse,
    summary="Get application statistics",
    description=(
        "Returns an aggregated statistics snapshot: total counts for users, "
        "projects, and tasks; task status breakdown (pending / in_progress / completed); "
        "completion percentage; and per-project / per-user task counts."
    ),
)
def get_statistics_endpoint(
    db: Session = Depends(get_db),
) -> StatisticsResponse:
    """Compute and return the full statistics payload."""
    return get_statistics(db)
