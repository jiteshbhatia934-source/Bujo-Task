"""
Task model — represents a single unit of work within a project.

Table: tasks
"""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Boolean,
    Enum,
    ForeignKey,
)
from sqlalchemy.orm import relationship
import enum

from app.database.base import Base


class TaskStatus(str, enum.Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"
    migrated = "migrated"
    cancelled = "cancelled"


class TaskPriority(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"


class Task(Base):
    """SQLAlchemy ORM model for the `tasks` table."""

    __tablename__ = "tasks"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="Auto-incrementing surrogate primary key",
    )

    title = Column(
        String(500),
        nullable=False,
        comment="Short summary of the task",
    )

    description = Column(
        Text,
        nullable=True,
        comment="Detailed notes or context for the task",
    )

    status = Column(
        Enum(TaskStatus),
        nullable=False,
        default=TaskStatus.todo,
        comment="Current lifecycle state",
    )

    priority = Column(
        Enum(TaskPriority),
        nullable=False,
        default=TaskPriority.medium,
        comment="Urgency/importance level of the task (low/medium/high)",
    )

    # Raw text due_date per Section 1 Task 1 (stores "next friday", "tomorrow", or "2026-09-30")
    due_date = Column(
        String(255),
        nullable=True,
        comment="Optional raw text deadline (e.g. 'next friday', 'tomorrow', '2026-09-30')",
    )

    is_pinned = Column(
        Boolean,
        nullable=False,
        default=False,
    )

    estimated_minutes = Column(
        Integer,
        nullable=True,
    )

    tags = Column(
        String(500),
        nullable=True,
    )

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    completed_at = Column(
        DateTime,
        nullable=True,
    )

    project_id = Column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    assigned_user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    project = relationship(
        "Project",
        back_populates="tasks",
    )

    assigned_user = relationship(
        "User",
        back_populates="tasks",
    )

    def __repr__(self) -> str:
        return (
            f"<Task id={self.id} title={self.title!r} "
            f"status={self.status} priority={self.priority}>"
        )
