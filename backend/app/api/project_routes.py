"""
Project routes — CRUD endpoints for the Project resource.

Base path (set in router.py): /api/v1/projects

Endpoints
---------
POST   /               Create a new project           → 201 Created
GET    /               List all projects               → 200 OK
GET    /{project_id}   Retrieve a single project       → 200 OK
PUT    /{project_id}   Update a project (PATCH semantics) → 200 OK
DELETE /{project_id}   Delete a project (cascade tasks)  → 204 No Content

All business logic lives in app.services.project_service.
This module only handles HTTP concerns: routing, dependency injection,
request parsing, and response shaping.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

# Database dependency — provides one session per request
from app.database import get_db

# Pydantic schemas — request validation and response serialisation
from app.schemas import ProjectCreate, ProjectUpdate, ProjectResponse

# Service layer — all business logic and DB operations live here
from app.services import (
    create_project,
    get_all_projects,
    get_project_by_id,
    update_project,
    delete_project,
)

# ---------------------------------------------------------------------------
# Router
# ---------------------------------------------------------------------------

router = APIRouter(
    prefix="/projects",
    tags=["Projects"],
)


# ---------------------------------------------------------------------------
# POST / — create a new project
# ---------------------------------------------------------------------------

@router.post(
    "/",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
    description=(
        "Creates a new project with an optional description and initial status. "
        "Returns the created project including the auto-assigned id and timestamps."
    ),
)
def create_project_endpoint(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Create and persist a new project."""
    return create_project(db, project_data)


# ---------------------------------------------------------------------------
# GET / — list all projects
# ---------------------------------------------------------------------------

@router.get(
    "/",
    response_model=list[ProjectResponse],
    status_code=status.HTTP_200_OK,
    summary="List all projects",
    description="Returns a list of all projects ordered by id ascending.",
)
def list_projects_endpoint(
    db: Session = Depends(get_db),
) -> list[ProjectResponse]:
    """Return all projects."""
    return get_all_projects(db)


# ---------------------------------------------------------------------------
# GET /{project_id} — retrieve a single project
# ---------------------------------------------------------------------------

@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a project by ID",
    description="Returns a single project identified by its primary key. Returns 404 if not found.",
)
def get_project_endpoint(
    project_id: int,
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Retrieve one project by primary key."""
    return get_project_by_id(db, project_id)


# ---------------------------------------------------------------------------
# PUT /{project_id} — update a project
# ---------------------------------------------------------------------------

@router.put(
    "/{project_id}",
    response_model=ProjectResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a project",
    description=(
        "Partially updates a project's fields (PATCH semantics — only provided "
        "fields are changed). Returns the updated project. Returns 404 if not found."
    ),
)
def update_project_endpoint(
    project_id: int,
    project_data: ProjectUpdate,
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Partially update an existing project."""
    return update_project(db, project_id, project_data)


# ---------------------------------------------------------------------------
# DELETE /{project_id} — delete a project
# ---------------------------------------------------------------------------

@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a project",
    description=(
        "Permanently deletes a project and all its associated tasks (cascade). "
        "Returns 404 if not found."
    ),
)
def delete_project_endpoint(
    project_id: int,
    db: Session = Depends(get_db),
) -> None:
    """Delete a project and cascade-delete its tasks."""
    delete_project(db, project_id)
