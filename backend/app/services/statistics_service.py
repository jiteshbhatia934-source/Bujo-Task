"""
Statistics service — aggregate counts and summaries from the database.

All functions accept a SQLAlchemy Session and return plain
JSON-serialisable Python dictionaries — no ORM objects are returned.
Route handlers can pass the result straight to FastAPI's response.

Available functions
-------------------
get_statistics(db)  — master function, returns the full statistics payload

Internal helpers (not exported):
    _count_tasks_per_project(db)
    _count_tasks_per_user(db)
"""

from __future__ import annotations

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus
from app.models.project import Project
from app.models.user import User


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _count_tasks_per_project(db: Session) -> list[dict]:
    """
    Return a list of dicts with task counts grouped by project.

    Each entry: {"project_id": int, "project_name": str, "task_count": int}

    Parameters
    ----------
    db : Active SQLAlchemy session.

    Returns
    -------
    List of dicts ordered by project_id ascending.
    """
    rows = (
        db.query(
            Project.id.label("project_id"),
            Project.name.label("project_name"),
            func.count(Task.id).label("task_count"),
        )
        .outerjoin(Task, Task.project_id == Project.id)
        .group_by(Project.id, Project.name)
        .order_by(Project.id)
        .all()
    )
    return [
        {
            "project_id": row.project_id,
            "project_name": row.project_name,
            "task_count": row.task_count,
        }
        for row in rows
    ]


def _count_tasks_per_user(db: Session) -> list[dict]:
    """
    Return a list of dicts with task counts grouped by assigned user.

    Only users who have at least one task assigned are included.
    An "unassigned" bucket is added for tasks with no user.

    Each entry: {"user_id": int | None, "user_name": str, "task_count": int}

    Parameters
    ----------
    db : Active SQLAlchemy session.

    Returns
    -------
    List of dicts ordered by user_id ascending (None last).
    """
    # Assigned tasks — grouped by user
    rows = (
        db.query(
            User.id.label("user_id"),
            User.name.label("user_name"),
            func.count(Task.id).label("task_count"),
        )
        .join(Task, Task.assigned_user_id == User.id)
        .group_by(User.id, User.name)
        .order_by(User.id)
        .all()
    )
    result = [
        {
            "user_id": row.user_id,
            "user_name": row.user_name,
            "task_count": row.task_count,
        }
        for row in rows
    ]

    # Unassigned tasks bucket
    unassigned_count: int = (
        db.query(func.count(Task.id))
        .filter(Task.assigned_user_id.is_(None))
        .scalar()
        or 0
    )
    if unassigned_count > 0:
        result.append(
            {
                "user_id": None,
                "user_name": "Unassigned",
                "task_count": unassigned_count,
            }
        )

    return result


# ---------------------------------------------------------------------------
# Public service function
# ---------------------------------------------------------------------------

def get_statistics(db: Session) -> dict:
    """
    Compute and return a full statistics snapshot of the application data.

    Counts are derived directly from the database using SQL aggregates —
    no Python-level loops over large result sets.

    Parameters
    ----------
    db : Active SQLAlchemy session (injected by FastAPI's Depends).

    Returns
    -------
    A JSON-serialisable dict with the following structure::

        {
            "total_users":         int,
            "total_projects":      int,
            "total_tasks":         int,
            "pending":             int,   # TaskStatus.todo
            "in_progress":         int,   # TaskStatus.in_progress
            "completed":           int,   # TaskStatus.done
            "completion_percentage": float,  # completed / total * 100
            "tasks_per_project":   list[dict],
            "tasks_per_user":      list[dict],
        }
    """
    # --- Scalar counts ---
    total_users: int = db.query(func.count(User.id)).scalar() or 0
    total_projects: int = db.query(func.count(Project.id)).scalar() or 0
    total_tasks: int = db.query(func.count(Task.id)).scalar() or 0

    pending: int = (
        db.query(func.count(Task.id))
        .filter(Task.status == TaskStatus.todo)
        .scalar()
        or 0
    )
    in_progress: int = (
        db.query(func.count(Task.id))
        .filter(Task.status == TaskStatus.in_progress)
        .scalar()
        or 0
    )
    completed: int = (
        db.query(func.count(Task.id))
        .filter(Task.status == TaskStatus.done)
        .scalar()
        or 0
    )

    # Completion percentage: (done / total) * 100, capped to 2 decimal places.
    # Guard against division-by-zero when there are no tasks.
    completion_percentage: float = (
        round((completed / total_tasks) * 100, 2) if total_tasks > 0 else 0.0
    )

    return {
        "total_users": total_users,
        "total_projects": total_projects,
        "total_tasks": total_tasks,
        "pending": pending,
        "in_progress": in_progress,
        "completed": completed,
        "completion_percentage": completion_percentage,
        "tasks_per_project": _count_tasks_per_project(db),
        "tasks_per_user": _count_tasks_per_user(db),
    }
