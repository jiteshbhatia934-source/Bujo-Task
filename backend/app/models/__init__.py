"""
Models package — public interface for all SQLAlchemy ORM models.

Importing this package ensures every model class is registered with
Base.metadata, so Base.metadata.create_all() in main.py will create
all tables in a single call.

Usage throughout the application:
    from app.models import User, Project, Task
    from app.models import TaskStatus, TaskPriority, ProjectStatus
"""

from app.models.user import User
from app.models.project import Project, ProjectStatus
from app.models.task import Task, TaskStatus, TaskPriority

__all__ = [
    # ORM model classes
    "User",
    "Project",
    "Task",
    # Enum types (useful for schemas / validators)
    "ProjectStatus",
    "TaskStatus",
    "TaskPriority",
]
