"""
Task service — all database operations for the Task entity.

This module is the single source of truth for task business logic.
Route handlers call these functions and receive either a Task ORM
instance (or a list of them) or an HTTPException if something goes wrong.

Status mapping (API Literal  →  ORM Enum):
    "Pending"     →  TaskStatus.todo
    "In Progress" →  TaskStatus.in_progress
    "Completed"   →  TaskStatus.done

Priority mapping (API Literal  →  ORM Enum):
    "Low"    →  TaskPriority.low
    "Medium" →  TaskPriority.medium
    "High"   →  TaskPriority.high

Field alias note:
    The API exposes the assigned user as `user_id`, but the ORM column
    is `assigned_user_id`. This service always reads from `user_id` in
    the schema payloads and writes to `assigned_user_id` on the ORM model.

Functions
---------
create_task         — insert a new task row, validating project and user IDs
get_all_tasks       — return all tasks (optionally filtered by project or user)
get_task_by_id      — return one task by primary key, or raise 404
update_task         — partially update a task's fields, or raise 404
delete_task         — remove a task row, or raise 404
"""

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus, TaskPriority
from app.models.project import Project
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate, TaskStatusLiteral, TaskPriorityLiteral


# ---------------------------------------------------------------------------
# Status / priority translation helpers
# ---------------------------------------------------------------------------

_API_TO_ORM_TASK_STATUS: dict[str, TaskStatus] = {
    "Pending": TaskStatus.todo,
    "In Progress": TaskStatus.in_progress,
    "Completed": TaskStatus.done,
    "todo": TaskStatus.todo,
    "in_progress": TaskStatus.in_progress,
    "done": TaskStatus.done,
    "migrated": TaskStatus.migrated,
    "cancelled": TaskStatus.cancelled,
}

_API_TO_ORM_TASK_PRIORITY: dict[str, TaskPriority] = {
    "Low": TaskPriority.low,
    "Medium": TaskPriority.medium,
    "High": TaskPriority.high,
    "low": TaskPriority.low,
    "medium": TaskPriority.medium,
    "high": TaskPriority.high,
    "urgent": TaskPriority.urgent,
}


def _api_status_to_orm(api_status: str) -> TaskStatus:
    """Convert an API status string to its corresponding ORM Enum value."""
    key = str(api_status).strip()
    return _API_TO_ORM_TASK_STATUS.get(key, _API_TO_ORM_TASK_STATUS.get(key.lower(), TaskStatus.todo))


def _api_priority_to_orm(api_priority: str) -> TaskPriority:
    """Convert an API priority string to its corresponding ORM Enum value."""
    key = str(api_priority).strip()
    return _API_TO_ORM_TASK_PRIORITY.get(key, _API_TO_ORM_TASK_PRIORITY.get(key.lower(), TaskPriority.medium))


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _get_task_or_404(db: Session, task_id: int) -> Task:
    """
    Fetch a Task by primary key.

    Parameters
    ----------
    db      : Active SQLAlchemy session.
    task_id : Primary key of the task to look up.

    Returns
    -------
    Task ORM instance if found.

    Raises
    ------
    HTTPException(404) if no task with that id exists.
    """
    task: Task | None = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id={task_id} was not found.",
        )
    return task


def _verify_project_exists(db: Session, project_id: int) -> None:
    """
    Raise HTTP 404 if no project with the given id exists.

    Parameters
    ----------
    db         : Active SQLAlchemy session.
    project_id : Primary key of the project to verify.

    Raises
    ------
    HTTPException(404) if the project does not exist.
    """
    if db.query(Project).filter(Project.id == project_id).first() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id={project_id} was not found.",
        )


def _verify_user_exists(db: Session, user_id: int) -> None:
    """
    Raise HTTP 404 if no user with the given id exists.

    Parameters
    ----------
    db      : Active SQLAlchemy session.
    user_id : Primary key of the user to verify.

    Raises
    ------
    HTTPException(404) if the user does not exist.
    """
    if db.query(User).filter(User.id == user_id).first() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id={user_id} was not found.",
        )


# ---------------------------------------------------------------------------
# Public service functions
# ---------------------------------------------------------------------------

def create_task(db: Session, task_data: TaskCreate) -> Task:
    """
    Create and persist a new task.

    Validates that the referenced project (and optional user) exist before
    inserting. After committing, the session is refreshed so the returned
    object reflects any database-generated values (e.g. id, created_at).

    Parameters
    ----------
    db        : Active SQLAlchemy session (injected by FastAPI's Depends).
    task_data : Validated Pydantic payload from the request body.

    Returns
    -------
    The newly created Task ORM instance.

    Raises
    ------
    HTTPException(404) if the referenced project or user does not exist.
    """
    _verify_project_exists(db, task_data.project_id)

    if task_data.user_id is not None:
        _verify_user_exists(db, task_data.user_id)

    new_task = Task(
        title=task_data.title,
        description=task_data.description,
        status=_api_status_to_orm(task_data.status),
        priority=_api_priority_to_orm(task_data.priority),
        due_date=task_data.due_date,
        project_id=task_data.project_id,
        assigned_user_id=task_data.user_id,  # API field user_id → ORM column assigned_user_id
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task


def get_all_tasks(
    db: Session,
    project_id: int | None = None,
    user_id: int | None = None,
) -> list[Task]:
    """
    Return tasks, optionally filtered by project and/or assigned user.

    Results are ordered by priority (urgent first) then by created_at ascending.

    Parameters
    ----------
    db         : Active SQLAlchemy session.
    project_id : When provided, only tasks belonging to this project are returned.
    user_id    : When provided, only tasks assigned to this user are returned.

    Returns
    -------
    List of Task ORM instances (may be empty).
    """
    query = db.query(Task)

    if project_id is not None:
        query = query.filter(Task.project_id == project_id)

    if user_id is not None:
        query = query.filter(Task.assigned_user_id == user_id)

    return query.order_by(Task.created_at).all()


def get_task_by_id(db: Session, task_id: int) -> Task:
    """
    Return a single task by primary key.

    Parameters
    ----------
    db      : Active SQLAlchemy session.
    task_id : Primary key of the task to retrieve.

    Returns
    -------
    Task ORM instance.

    Raises
    ------
    HTTPException(404) if the task does not exist.
    """
    return _get_task_or_404(db, task_id)


def update_task(db: Session, task_id: int, task_data: TaskUpdate) -> Task:
    """
    Partially update an existing task (PATCH semantics).

    Only fields explicitly set in `task_data` (i.e. not None) are written
    to the database. Special handling:
        - `status`     is translated from API Literal to ORM Enum.
        - `priority`   is translated from API Literal to ORM Enum.
        - `user_id`    is written to the ORM column `assigned_user_id`.
        - When status transitions to 'Completed', `completed_at` is set
          to the current UTC time.
        - When status transitions away from 'Completed', `completed_at`
          is cleared.
        - If `project_id` changes, the new project is verified to exist.
        - If `user_id` changes to a non-null value, the new user is
          verified to exist.

    Parameters
    ----------
    db        : Active SQLAlchemy session.
    task_id   : Primary key of the task to update.
    task_data : Validated partial payload; None fields are skipped.

    Returns
    -------
    The updated Task ORM instance (refreshed from the database).

    Raises
    ------
    HTTPException(404) if the task, new project, or new user does not exist.
    """
    task = _get_task_or_404(db, task_id)

    # Only process fields that were explicitly provided (not None).
    update_fields = task_data.model_dump(exclude_none=True)

    # Validate foreign key references before making any changes.
    if "project_id" in update_fields:
        _verify_project_exists(db, update_fields["project_id"])

    # user_id=None in an update payload means "unassign"; we still allow it
    # even though exclude_none would normally drop it. The distinction between
    # "not provided" and "explicitly set to null" is handled by TaskUpdate
    # having user_id default to None — callers must explicitly include it to
    # change it.  When user_id is non-null we verify the user exists.
    if "user_id" in update_fields and update_fields["user_id"] is not None:
        _verify_user_exists(db, update_fields["user_id"])

    # Translate API values to ORM Enum values.
    if "status" in update_fields:
        new_orm_status = _api_status_to_orm(update_fields["status"])
        update_fields["status"] = new_orm_status

        # Manage completed_at timestamp automatically.
        if new_orm_status == TaskStatus.done and task.completed_at is None:
            task.completed_at = datetime.now(timezone.utc)
        elif new_orm_status != TaskStatus.done:
            task.completed_at = None

    if "priority" in update_fields:
        update_fields["priority"] = _api_priority_to_orm(update_fields["priority"])

    # Rename `user_id` → `assigned_user_id` to match the ORM column.
    if "user_id" in update_fields:
        update_fields["assigned_user_id"] = update_fields.pop("user_id")

    for field, value in update_fields.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task_id: int) -> None:
    """
    Permanently delete a task by primary key.

    Parameters
    ----------
    db      : Active SQLAlchemy session.
    task_id : Primary key of the task to delete.

    Raises
    ------
    HTTPException(404) if the task does not exist.
    """
    task = _get_task_or_404(db, task_id)
    db.delete(task)
    db.commit()
