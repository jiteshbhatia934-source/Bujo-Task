"""
User model — represents an application user.

Table: users

Relationships:
    - A User can be assigned to many Tasks (one-to-many).
      Access via: user.tasks  →  list[Task]
      Reverse on Task side: task.assigned_user  →  User | None
"""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship

# Import the shared declarative base that all models must inherit from.
# This registers the model with Base.metadata so create_all() picks it up.
from app.database.base import Base


class User(Base):
    """SQLAlchemy ORM model for the `users` table."""

    __tablename__ = "users"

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
        comment="Full display name of the user",
    )

    email = Column(
        String(255),
        nullable=False,
        unique=True,
        index=True,
        comment="Unique email address used for identification",
    )

    # ------------------------------------------------------------------
    # Timestamps
    # ------------------------------------------------------------------
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="UTC timestamp of when the user record was created",
    )

    # ------------------------------------------------------------------
    # Relationships
    # ------------------------------------------------------------------
    # back_populates keeps both sides of the relationship in sync.
    # "assigned_user" is the attribute name defined on the Task model.
    tasks = relationship(
        "Task",
        back_populates="assigned_user",
        # When a User is deleted, un-assign their tasks rather than
        # deleting the tasks (set user_id to NULL).
        passive_deletes=True,
    )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email!r}>"
