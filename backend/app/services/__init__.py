"""
Services package — public interface for all business logic and CRUD functions.

Import from here throughout the application instead of referencing
individual service modules directly. This keeps route handler imports
short and allows internal restructuring without touching every consumer.

Usage:
    from app.services import (
        create_user, get_all_users, get_user_by_id, update_user, delete_user,
    )
    from app.services import (
        create_project, get_all_projects, get_project_by_id,
        update_project, delete_project,
    )
    from app.services import (
        create_task, get_all_tasks, get_task_by_id, update_task, delete_task,
    )
    from app.services import get_statistics
"""

# ---------------------------------------------------------------------------
# User service functions
# ---------------------------------------------------------------------------
from app.services.user_service import (
    create_user,
    get_all_users,
    get_user_by_id,
    update_user,
    delete_user,
)

# ---------------------------------------------------------------------------
# Project service functions
# ---------------------------------------------------------------------------
from app.services.project_service import (
    create_project,
    get_all_projects,
    get_project_by_id,
    update_project,
    delete_project,
)

# ---------------------------------------------------------------------------
# Task service functions
# ---------------------------------------------------------------------------
from app.services.task_service import (
    create_task,
    get_all_tasks,
    get_task_by_id,
    update_task,
    delete_task,
)

# ---------------------------------------------------------------------------
# Statistics service functions
# ---------------------------------------------------------------------------
from app.services.statistics_service import get_statistics

# ---------------------------------------------------------------------------
# Public API of this package
# ---------------------------------------------------------------------------
__all__ = [
    # User
    "create_user",
    "get_all_users",
    "get_user_by_id",
    "update_user",
    "delete_user",
    # Project
    "create_project",
    "get_all_projects",
    "get_project_by_id",
    "update_project",
    "delete_project",
    # Task
    "create_task",
    "get_all_tasks",
    "get_task_by_id",
    "update_task",
    "delete_task",
    # Statistics
    "get_statistics",
]
