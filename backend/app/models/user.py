"""
User model — represents an application user.

Table: users
"""

from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship

from app.database.base import Base


class User(Base):
    """SQLAlchemy ORM model for the `users` table."""

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        comment="Auto-incrementing surrogate primary key",
    )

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

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="UTC timestamp of when the user record was created",
    )

    projects = relationship(
        "Project",
        back_populates="owner",
        passive_deletes=True,
    )

    tasks = relationship(
        "Task",
        back_populates="assigned_user",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email!r}>"
