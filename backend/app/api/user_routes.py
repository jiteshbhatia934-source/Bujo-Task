"""
User routes — CRUD endpoints for the User resource.

Base path (set in router.py): /api/v1/users

Endpoints
---------
POST   /           Create a new user              → 201 Created
GET    /           List all users                 → 200 OK
GET    /{user_id}  Retrieve a single user         → 200 OK
PUT    /{user_id}  Update a user (partial/PATCH)  → 200 OK
DELETE /{user_id}  Delete a user                  → 204 No Content

All business logic lives in app.services.user_service.
This module only handles HTTP concerns: routing, dependency injection,
request parsing, and response shaping.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

# Database dependency — provides one session per request
from app.database import get_db

# Pydantic schemas — request validation and response serialisation
from app.schemas import UserCreate, UserUpdate, UserResponse

# Service layer — all business logic and DB operations live here
from app.services import (
    create_user,
    get_all_users,
    get_user_by_id,
    update_user,
    delete_user,
)

# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

# The prefix and tags are applied here so router.py only needs to include
# this router without repeating the configuration.
router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


# ---------------------------------------------------------------------------
# POST / — create a new user
# ---------------------------------------------------------------------------

@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description=(
        "Registers a new user with a unique email address. "
        "Returns the created user including the auto-assigned id and timestamp."
    ),
)
def create_user_endpoint(
    user_data: UserCreate,
    db: Session = Depends(get_db),
) -> UserResponse:
    """Create and persist a new user."""
    return create_user(db, user_data)


# ---------------------------------------------------------------------------
# GET / — list all users
# ---------------------------------------------------------------------------

@router.get(
    "/",
    response_model=list[UserResponse],
    status_code=status.HTTP_200_OK,
    summary="List all users",
    description="Returns a list of all registered users ordered by id ascending.",
)
def list_users_endpoint(
    db: Session = Depends(get_db),
) -> list[UserResponse]:
    """Return all users."""
    return get_all_users(db)


# ---------------------------------------------------------------------------
# GET /{user_id} — retrieve a single user
# ---------------------------------------------------------------------------

@router.get(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a user by ID",
    description="Returns a single user identified by their primary key. Returns 404 if not found.",
)
def get_user_endpoint(
    user_id: int,
    db: Session = Depends(get_db),
) -> UserResponse:
    """Retrieve one user by primary key."""
    return get_user_by_id(db, user_id)


# ---------------------------------------------------------------------------
# PUT /{user_id} — update a user
# ---------------------------------------------------------------------------

@router.put(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a user",
    description=(
        "Partially updates a user's fields (PATCH semantics — only provided "
        "fields are changed). Returns the updated user. Returns 404 if not found, "
        "400 if the new email is already taken."
    ),
)
def update_user_endpoint(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
) -> UserResponse:
    """Partially update an existing user."""
    return update_user(db, user_id, user_data)


# ---------------------------------------------------------------------------
# DELETE /{user_id} — delete a user
# ---------------------------------------------------------------------------

@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a user",
    description=(
        "Permanently deletes a user by id. Tasks assigned to this user will "
        "have their assignment cleared (set to null). Returns 404 if not found."
    ),
)
def delete_user_endpoint(
    user_id: int,
    db: Session = Depends(get_db),
) -> None:
    """Delete a user by primary key."""
    delete_user(db, user_id)
