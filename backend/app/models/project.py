"""
Project model — represents a collection of related tasks.

Table: projects
"""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
import enum

from app.database.base import Base


class ProjectStatus(str, enum.Enum):
    active = "active"
    on_hold = "on_hold"
    completed = "completed"
    archived = "archived"


class Project(Base):
    """SQLAlchemy ORM model for the `projects` table."""

    __tablename__ = "projects"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="Auto-incrementing surrogate primary key",
    )

    name = Column(
        String(255),
        nullable=False,
        comment="Short display name for the project",
    )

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

    owner_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="ID of the user who owns this project",
    )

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

    owner = relationship(
        "User",
        back_populates="projects",
    )

    tasks = relationship(
        "Task",
        back_populates="project",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<Project id={self.id} name={self.name!r} status={self.status}>"
