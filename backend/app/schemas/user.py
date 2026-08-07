"""
User Pydantic schemas — request validation and API response shapes.

Three schemas cover the full lifecycle of a User resource:

    UserCreate   — fields accepted when creating a new user (POST /users)
    UserUpdate   — fields accepted when updating a user   (PATCH /users/{id})
    UserResponse — fields returned to the client in API responses

Separation of concerns:
    - Create/Update schemas define what the client is *allowed* to send.
    - Response schema defines what the server *always* returns.
    - The ORM model (app.models.user.User) is never exposed directly.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------------------------------------------------------------------------
# UserCreate — payload for POST /users
# ---------------------------------------------------------------------------

class UserCreate(BaseModel):
    """
    Schema for creating a new user.

    Both fields are required. The email is validated as a properly
    formatted address by Pydantic's EmailStr type.
    """

    name: str = Field(
        ...,
        min_length=1,
        max_length=255,
        description="Full display name of the user",
        examples=["Alice Johnson"],
    )

    email: EmailStr = Field(
        ...,
        description="Unique email address — used to identify the user",
        examples=["alice@example.com"],
    )


# ---------------------------------------------------------------------------
# UserUpdate — payload for PATCH /users/{id}
# ---------------------------------------------------------------------------

class UserUpdate(BaseModel):
    """
    Schema for partially updating an existing user.

    Every field is optional so the client can send only the fields
    they want to change (standard PATCH semantics).
    A field set to None means "leave unchanged", not "clear the value".
    """

    name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="New display name (omit to leave unchanged)",
        examples=["Alice M. Johnson"],
    )

    email: EmailStr | None = Field(
        default=None,
        description="New email address (omit to leave unchanged)",
        examples=["alice.new@example.com"],
    )


# ---------------------------------------------------------------------------
# UserResponse — shape returned by all user endpoints
# ---------------------------------------------------------------------------

class UserResponse(BaseModel):
    """
    Schema for user data returned in API responses.

    from_attributes=True tells Pydantic to read data from SQLAlchemy
    ORM objects (which expose fields as attributes) instead of plain dicts.
    This allows direct use of ORM instances in route return values.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Auto-assigned primary key of the user")

    name: str = Field(description="Full display name of the user")

    email: EmailStr = Field(description="Unique email address of the user")

    created_at: datetime = Field(
        description="UTC timestamp of when the user account was created"
    )
