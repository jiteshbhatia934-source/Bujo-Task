"""
Project service — all database operations for the Project entity.

This module is the single source of truth for project business logic.
Route handlers call these functions and receive either a Project ORM
instance (or a list of them) or an HTTPException if something goes wrong.

Status mapping (API Literal  →  ORM Enum):
    "Pending"     →  ProjectStatus.active
    "In Progress" →  ProjectStatus.on_hold   (closest semantic match)
    "Completed"   →  ProjectStatus.completed

Functions
---------
create_project      — insert a new project row
get_all_projects    — return every project in the database
get_project_by_id   — return one project by primary key, or raise 404
update_project      — partially update a project's fields, or raise 404
delete_project      — remove a project row and cascade-delete its tasks, or raise 404
"""

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.project import Project, ProjectStatus
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectStatusLiteral


# ---------------------------------------------------------------------------
# Status translation helpers
# ---------------------------------------------------------------------------

# Map the API-facing Literal strings to SQLAlchemy ORM Enum values.
_API_TO_ORM_STATUS: dict[str, ProjectStatus] = {
    "Pending": ProjectStatus.active,
    "In Progress": ProjectStatus.on_hold,
    "Completed": ProjectStatus.completed,
}

# Map ORM Enum values back to API-facing strings for response serialisation.
_ORM_TO_API_STATUS: dict[ProjectStatus, str] = {v: k for k, v in _API_TO_ORM_STATUS.items()}


def _api_status_to_orm(api_status: ProjectStatusLiteral) -> ProjectStatus:
    """Convert an API status string to its corresponding ORM Enum value."""
    return _API_TO_ORM_STATUS[api_status]


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _get_project_or_404(db: Session, project_id: int) -> Project:
    """
    Fetch a Project by primary key.

    Parameters
    ----------
    db         : Active SQLAlchemy session.
    project_id : Primary key of the project to look up.

    Returns
    -------
    Project ORM instance if found.

    Raises
    ------
    HTTPException(404) if no project with that id exists.
    """
    project: Project | None = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with id={project_id} was not found.",
        )
    return project


# ---------------------------------------------------------------------------
# Public service functions
# ---------------------------------------------------------------------------

def create_project(db: Session, project_data: ProjectCreate) -> Project:
    """
    Create and persist a new project.

    After committing, the session is refreshed so the returned object
    reflects any database-generated values (e.g. id, created_at).

    Parameters
    ----------
    db           : Active SQLAlchemy session (injected by FastAPI's Depends).
    project_data : Validated Pydantic payload from the request body.

    Returns
    -------
    The newly created Project ORM instance.
    """
    new_project = Project(
        name=project_data.name,
        description=project_data.description,
        status=_api_status_to_orm(project_data.status),
    )
    db.add(new_project)
    db.commit()
    db.refresh(new_project)
    return new_project


def get_all_projects(db: Session) -> list[Project]:
    """
    Return all projects ordered by id ascending.

    Parameters
    ----------
    db : Active SQLAlchemy session.

    Returns
    -------
    List of Project ORM instances (may be empty).
    """
    return db.query(Project).order_by(Project.id).all()


def get_project_by_id(db: Session, project_id: int) -> Project:
    """
    Return a single project by primary key.

    Parameters
    ----------
    db         : Active SQLAlchemy session.
    project_id : Primary key of the project to retrieve.

    Returns
    -------
    Project ORM instance.

    Raises
    ------
    HTTPException(404) if the project does not exist.
    """
    return _get_project_or_404(db, project_id)


def update_project(db: Session, project_id: int, project_data: ProjectUpdate) -> Project:
    """
    Partially update an existing project (PATCH semantics).

    Only fields explicitly set in `project_data` (i.e. not None) are written
    to the database. This means a client can update just the name without
    touching the status, and vice versa.

    Parameters
    ----------
    db           : Active SQLAlchemy session.
    project_id   : Primary key of the project to update.
    project_data : Validated partial payload; None fields are skipped.

    Returns
    -------
    The updated Project ORM instance (refreshed from the database).

    Raises
    ------
    HTTPException(404) if the project does not exist.
    """
    project = _get_project_or_404(db, project_id)

    # Only iterate over fields that were explicitly provided (not None).
    update_fields = project_data.model_dump(exclude_none=True)

    # Translate API status string to ORM Enum before writing.
    if "status" in update_fields:
        update_fields["status"] = _api_status_to_orm(update_fields["status"])

    for field, value in update_fields.items():
        setattr(project, field, value)

    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project_id: int) -> None:
    """
    Permanently delete a project by primary key.

    All tasks belonging to this project will be deleted automatically
    due to the CASCADE rule defined on the Task model's foreign key
    (ForeignKey("projects.id", ondelete="CASCADE")).

    Parameters
    ----------
    db         : Active SQLAlchemy session.
    project_id : Primary key of the project to delete.

    Raises
    ------
    HTTPException(404) if the project does not exist.
    """
    project = _get_project_or_404(db, project_id)
    db.delete(project)
    db.commit()
