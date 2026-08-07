"""
Schemas package — public interface for all Pydantic V2 schemas.

Import from here throughout the application instead of referencing
individual schema modules directly. This keeps route handler imports
short and allows internal restructuring without touching every consumer.

Usage:
    from app.schemas import UserCreate, UserResponse
    from app.schemas import ProjectCreate, ProjectUpdate, ProjectResponse
    from app.schemas import TaskCreate, TaskUpdate, TaskResponse
    from app.schemas import TaskStatusLiteral, TaskPriorityLiteral
"""

# ---------------------------------------------------------------------------
# User schemas
# ---------------------------------------------------------------------------
from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
)

# ---------------------------------------------------------------------------
# Project schemas
# ---------------------------------------------------------------------------
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectStatusLiteral,
)

# ---------------------------------------------------------------------------
# Task schemas
# ---------------------------------------------------------------------------
from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskResponse,
    TaskStatusLiteral,
    TaskPriorityLiteral,
)

# ---------------------------------------------------------------------------
# Public API of this package
# ---------------------------------------------------------------------------
__all__ = [
    # User
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    # Project
    "ProjectCreate",
    "ProjectUpdate",
    "ProjectResponse",
    "ProjectStatusLiteral",
    # Task
    "TaskCreate",
    "TaskUpdate",
    "TaskResponse",
    "TaskStatusLiteral",
    "TaskPriorityLiteral",
]
