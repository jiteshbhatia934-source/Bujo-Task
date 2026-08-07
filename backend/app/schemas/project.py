"""
Project Pydantic schemas — request validation and API response shapes.

Three schemas cover the full lifecycle of a Project resource:

    ProjectCreate   — fields accepted when creating a project (POST /projects)
    ProjectUpdate   — fields accepted when updating a project (PATCH /projects/{id})
    ProjectResponse — fields returned to the client in API responses

Note on status values:
    The API contract uses human-readable Literal strings
    ("Pending", "In Progress", "Completed") which are independent of the
    SQLAlchemy Enum values stored in the database. Route handlers are
    responsible for mapping between the two layers.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# ---------------------------------------------------------------------------
# Reusable type alias for project status
# ---------------------------------------------------------------------------

# The three status values exposed through the API.
# Using Literal instead of a full Enum keeps the OpenAPI schema simple and
# produces clearer validation error messages.
ProjectStatusLiteral = Literal["Pending", "In Progress", "Completed"]


# ---------------------------------------------------------------------------
# ProjectCreate — payload for POST /projects
# ---------------------------------------------------------------------------

class ProjectCreate(BaseModel):
    """
    Schema for creating a new project.

    Only `name` is required. All other fields are optional and default
    to sensible values when omitted.
    """

    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Short display name for the project",
        examples=["Q3 Marketing Campaign"],
    )

    description: str | None = Field(
        default=None,
        description="Longer description of the project's goals or scope",
        examples=["Plan and execute all marketing activities for Q3 2026"],
    )

    status: ProjectStatusLiteral = Field(
        default="Pending",
        description="Initial lifecycle state of the project",
    )


# ---------------------------------------------------------------------------
# ProjectUpdate — payload for PATCH /projects/{id}
# ---------------------------------------------------------------------------

class ProjectUpdate(BaseModel):
    """
    Schema for partially updating an existing project.

    Every field is optional — only the provided fields will be changed
    (standard PATCH semantics). Omitting a field leaves it unchanged.
    """

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="New display name (omit to leave unchanged)",
        examples=["Q3 Marketing — Revised"],
    )

    description: str | None = Field(
        default=None,
        description="New description (omit to leave unchanged)",
    )

    status: ProjectStatusLiteral | None = Field(
        default=None,
        description="New lifecycle state (omit to leave unchanged)",
    )


# ---------------------------------------------------------------------------
# ProjectResponse — shape returned by all project endpoints
# ---------------------------------------------------------------------------

class ProjectResponse(BaseModel):
    """
    Schema for project data returned in API responses.

    from_attributes=True enables reading directly from SQLAlchemy ORM
    objects so route handlers can return model instances without manually
    converting them to dicts.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Auto-assigned primary key of the project")

    name: str = Field(description="Display name of the project")

    description: str | None = Field(
        description="Optional description of the project"
    )

    status: str = Field(
        description="Current lifecycle state of the project"
    )

    created_at: datetime = Field(
        description="UTC timestamp of when the project was created"
    )
