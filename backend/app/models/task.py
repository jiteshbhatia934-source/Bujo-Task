"""
Task model — represents a single unit of work within a project.

Table: tasks

Relationships:
    - A Task belongs to one Project (many-to-one).
      Access via: task.project  →  Project
      Reverse on Project side: project.tasks  →  list[Task]

    - A Task can be optionally assigned to one User (many-to-one).
      Access via: task.assigned_user  →  User | None
      Reverse on User side: user.tasks  →  list[Task]
"""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Date,
    Boolean,
    Enum,
    ForeignKey,
)
from sqlalchemy.orm import relationship
import enum

from app.database.base import Base


class TaskStatus(str, enum.Enum):
    """Valid lifecycle states for a task (Bujo-inspired)."""
    todo = "todo"           # ○ — open / not started
    in_progress = "in_progress"  # ◐ — actively being worked on
    done = "done"           # ● — completed
    migrated = "migrated"   # > — migrated to a future date/log
    cancelled = "cancelled"  # ✕ — deliberately abandoned


class TaskPriority(str, enum.Enum):
    """Priority levels for a task."""
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"


class Task(Base):
    """SQLAlchemy ORM model for the `tasks` table."""

    __tablename__ = "tasks"

    # ------------------------------------------------------------------
    # Primary key
    # ------------------------------------------------------------------
    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="Auto-incrementing surrogate primary key",
    )

    # ------------------------------------------------------------------
    # Required fields
    # ------------------------------------------------------------------
    title = Column(
        String(500),
        nullable=False,
        comment="Short summary of the task",
    )

    # ------------------------------------------------------------------
    # Optional fields
    # ------------------------------------------------------------------
    description = Column(
        Text,
        nullable=True,
        comment="Detailed notes or context for the task",
    )

    status = Column(
        Enum(TaskStatus),
        nullable=False,
        default=TaskStatus.todo,
        comment="Current lifecycle state (Bujo symbols mapped to values)",
    )

    priority = Column(
        Enum(TaskPriority),
        nullable=False,
        default=TaskPriority.medium,
        comment="Urgency/importance level of the task",
    )

    due_date = Column(
        Date,
        nullable=True,
        comment="Optional deadline date for the task (date only, no time)",
    )

    is_pinned = Column(
        Boolean,
        nullable=False,
        default=False,
        comment="Whether the task is pinned to the top of its list",
    )

    estimated_minutes = Column(
        Integer,
        nullable=True,
        comment="Estimated time to complete the task, in minutes",
    )

    tags = Column(
        String(500),
        nullable=True,
        comment="Comma-separated tags for filtering/grouping (e.g. 'work,urgent')",
    )

    # ------------------------------------------------------------------
    # Timestamps
    # ------------------------------------------------------------------
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="UTC timestamp of when the task record was created",
    )

    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="UTC timestamp of the last update to this record",
    )

    completed_at = Column(
        DateTime,
        nullable=True,
        comment="UTC timestamp of when the task was marked as done",
    )

    # ------------------------------------------------------------------
    # Foreign keys
    # ------------------------------------------------------------------
    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="ID of the project this task belongs to",
    )

    assigned_user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="ID of the user assigned to this task (nullable)",
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------
    # back_populates keeps both sides of the relationship in sync.
    project = relationship(
        "Project",
        back_populates="tasks",
    )

    assigned_user = relationship(
        "User",
        back_populates="tasks",
    )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def __repr__(self) -> str:
        return (
            f"<Task id={self.id} title={self.title!r} "
            f"status={self.status} priority={self.priority}>"
        )
