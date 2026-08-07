"""
Project model — represents a collection of related tasks.

Table: projects

Relationships:
    - A Project can have many Tasks (one-to-many).
      Access via: project.tasks  →  list[Task]
      Reverse on Task side: task.project  →  Project
"""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Text, DateTime, Enum
from sqlalchemy.orm import relationship
import enum

from app.database.base import Base


class ProjectStatus(str, enum.Enum):
    """Valid lifecycle states for a project."""
    active = "active"
    on_hold = "on_hold"
    completed = "completed"
    archived = "archived"


class Project(Base):
    """SQLAlchemy ORM model for the `projects` table."""

    __tablename__ = "projects"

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
    name = Column(
        String(255),
        nullable=False,
        comment="Short display name for the project",
    )

    # ------------------------------------------------------------------
    # Optional fields
    # ------------------------------------------------------------------
    description = Column(
        Text,
        nullable=True,
        comment="Longer description of the project's purpose or scope",
    )

    status = Column(
        Enum(ProjectStatus),
        nullable=False,
        default=ProjectStatus.active,
        comment="Current lifecycle state of the project",
    )

    color = Column(
        String(7),
        nullable=True,
        comment="Optional hex color code (e.g. '#4A90E2') for UI theming",
    )

    # ------------------------------------------------------------------
    # Timestamps
    # ------------------------------------------------------------------
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="UTC timestamp of when the project record was created",
    )

    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="UTC timestamp of the last update to this record",
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------
    # back_populates keeps both sides of the relationship in sync.
    # "project" is the attribute name defined on the Task model.
    tasks = relationship(
        "Task",
        back_populates="project",
        # When a Project is deleted, all its Tasks are also deleted.
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def __repr__(self) -> str:
        return f"<Project id={self.id} name={self.name!r} status={self.status}>"
