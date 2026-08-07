"""
User service — all database operations for the User entity.

This module is the single source of truth for user business logic.
Route handlers call these functions and receive either a User ORM
instance (or a list of them) or an HTTPException if something goes wrong.

Functions
---------
create_user      — insert a new user row, enforcing email uniqueness
get_all_users    — return every user in the database
get_user_by_id   — return one user by primary key, or raise 404
update_user      — partially update a user's fields, or raise 404 / 400
delete_user      — remove a user row, or raise 404
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _get_user_or_404(db: Session, user_id: int) -> User:
    """
    Fetch a User by primary key.

    Parameters
    ----------
    db      : Active SQLAlchemy session.
    user_id : Primary key of the user to look up.

    Returns
    -------
    User ORM instance if found.

    Raises
    ------
    HTTPException(404) if no user with that id exists.
    """
    user: User | None = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id={user_id} was not found.",
        )
    return user


def _check_email_unique(db: Session, email: str, exclude_id: int | None = None) -> None:
    """
    Raise HTTP 400 if another user already owns the given email.

    Parameters
    ----------
    db         : Active SQLAlchemy session.
    email      : The email address to check.
    exclude_id : When updating, pass the current user's id so we don't
                 flag the existing record as a duplicate.

    Raises
    ------
    HTTPException(400) if the email is already taken.
    """
    query = db.query(User).filter(User.email == email)
    if exclude_id is not None:
        query = query.filter(User.id != exclude_id)
    if query.first() is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Email '{email}' is already registered.",
        )


# ---------------------------------------------------------------------------
# Public service functions
# ---------------------------------------------------------------------------

def create_user(db: Session, user_data: UserCreate) -> User:
    """
    Create and persist a new user.

    Validates that the email is not already taken before inserting.
    After committing, the session is refreshed so the returned object
    reflects any database-generated values (e.g. id, created_at).

    Parameters
    ----------
    db        : Active SQLAlchemy session (injected by FastAPI's Depends).
    user_data : Validated Pydantic payload from the request body.

    Returns
    -------
    The newly created User ORM instance.

    Raises
    ------
    HTTPException(400) if the email already exists.
    """
    _check_email_unique(db, str(user_data.email))

    new_user = User(
        name=user_data.name,
        email=str(user_data.email),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


def get_all_users(db: Session) -> list[User]:
    """
    Return all users ordered by id ascending.

    Parameters
    ----------
    db : Active SQLAlchemy session.

    Returns
    -------
    List of User ORM instances (may be empty).
    """
    return db.query(User).order_by(User.id).all()


def get_user_by_id(db: Session, user_id: int) -> User:
    """
    Return a single user by primary key.

    Parameters
    ----------
    db      : Active SQLAlchemy session.
    user_id : Primary key of the user to retrieve.

    Returns
    -------
    User ORM instance.

    Raises
    ------
    HTTPException(404) if the user does not exist.
    """
    return _get_user_or_404(db, user_id)


def update_user(db: Session, user_id: int, user_data: UserUpdate) -> User:
    """
    Partially update an existing user (PATCH semantics).

    Only fields explicitly set in `user_data` (i.e. not None) are written
    to the database. This means a client can update just the name without
    touching the email, and vice versa.

    Parameters
    ----------
    db        : Active SQLAlchemy session.
    user_id   : Primary key of the user to update.
    user_data : Validated partial payload; None fields are skipped.

    Returns
    -------
    The updated User ORM instance (refreshed from the database).

    Raises
    ------
    HTTPException(404) if the user does not exist.
    HTTPException(400) if the new email is already taken by another user.
    """
    user = _get_user_or_404(db, user_id)

    # Only iterate over fields that were explicitly provided (not None).
    update_fields = user_data.model_dump(exclude_none=True)

    if "email" in update_fields:
        _check_email_unique(db, update_fields["email"], exclude_id=user_id)

    for field, value in update_fields.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user_id: int) -> None:
    """
    Permanently delete a user by primary key.

    Tasks assigned to this user will have their `assigned_user_id` set
    to NULL automatically (enforced by the FK ON DELETE SET NULL constraint
    defined on the Task model).

    Parameters
    ----------
    db      : Active SQLAlchemy session.
    user_id : Primary key of the user to delete.

    Raises
    ------
    HTTPException(404) if the user does not exist.
    """
    user = _get_user_or_404(db, user_id)
    db.delete(user)
    db.commit()
