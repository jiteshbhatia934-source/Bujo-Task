"""
Task routes — CRUD endpoints for the Task resource.

Base path (set in router.py): /api/v1/tasks

Endpoints
---------
POST   /             Create a new task                          → 201 Created
GET    /             List all tasks (optional filters)          → 200 OK
GET    /{task_id}    Retrieve a single task                     → 200 OK
PUT    /{task_id}    Update a task (PATCH semantics)            → 200 OK
DELETE /{task_id}    Delete a task                              → 204 No Content

Query Parameters for GET /
--------------------------
project_id : int | None  — filter tasks by project
user_id    : int | None  — filter tasks by assigned user

All business logic lives in app.services.task_service.
This module only handles HTTP concerns: routing, dependency injection,
request parsing, and response shaping.
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

# Database dependency — provides one session per request
from app.database import get_db

# Pydantic schemas — request validation and response serialisation
from app.schemas import TaskCreate, TaskUpdate, TaskResponse

# Service layer — all business logic and DB operations live here
from app.services import (
    create_task,
    get_all_tasks,
    get_task_by_id,
    update_task,
    delete_task,
)

# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"],
)


# ---------------------------------------------------------------------------
# POST / — create a new task
# ---------------------------------------------------------------------------

@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description=(
        "Creates a new task linked to an existing project. "
        "Optionally assigns the task to a user. "
        "Returns the created task including the auto-assigned id and timestamps. "
        "Returns 404 if the referenced project or user does not exist."
    ),
)
def create_task_endpoint(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
) -> TaskResponse:
    """Create and persist a new task."""
    return create_task(db, task_data)


# ---------------------------------------------------------------------------
# GET / — list all tasks (with optional filtering)
# ---------------------------------------------------------------------------

@router.get(
    "/",
    response_model=list[TaskResponse],
    status_code=status.HTTP_200_OK,
    summary="List tasks",
    description=(
        "Returns a list of tasks ordered by created_at ascending. "
        "Use `project_id` to filter by project, `user_id` to filter by "
        "assigned user. Both filters can be combined."
    ),
)
def list_tasks_endpoint(
    project_id: int | None = Query(
        default=None,
        gt=0,
        description="Filter tasks belonging to this project ID",
    ),
    user_id: int | None = Query(
        default=None,
        gt=0,
        description="Filter tasks assigned to this user ID",
    ),
    db: Session = Depends(get_db),
) -> list[TaskResponse]:
    """Return all tasks, optionally filtered by project and/or assigned user."""
    return get_all_tasks(db, project_id=project_id, user_id=user_id)


# ---------------------------------------------------------------------------
# GET /{task_id} — retrieve a single task
# ---------------------------------------------------------------------------

@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a task by ID",
    description="Returns a single task identified by its primary key. Returns 404 if not found.",
)
def get_task_endpoint(
    task_id: int,
    db: Session = Depends(get_db),
) -> TaskResponse:
    """Retrieve one task by primary key."""
    return get_task_by_id(db, task_id)


# ---------------------------------------------------------------------------
# PUT /{task_id} — update a task
# ---------------------------------------------------------------------------

@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a task",
    description=(
        "Partially updates a task's fields (PATCH semantics — only provided "
        "fields are changed). Status transitions to 'Completed' automatically "
        "set the `completed_at` timestamp; transitioning away clears it. "
        "Returns 404 if the task, new project, or new user does not exist."
    ),
)
def update_task_endpoint(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
) -> TaskResponse:
    """Partially update an existing task."""
    return update_task(db, task_id, task_data)


# ---------------------------------------------------------------------------
# DELETE /{task_id} — delete a task
# ---------------------------------------------------------------------------

@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
    description=(
        "Permanently deletes a task by id. "
        "Returns 404 if not found."
    ),
)
def delete_task_endpoint(
    task_id: int,
    db: Session = Depends(get_db),
) -> None:
    """Delete a task by primary key."""
    delete_task(db, task_id)
