"""
AI Quick Add API routes per Section 3 specification.
Endpoints:
  POST /tasks/quick-add
  POST /ai/tasks/quick-add
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.schemas.quick_add import QuickAddRequest
from app.schemas.task import TaskResponse
from app.database.session import get_db
from app.ai import service as ai_service

router = APIRouter(tags=["AI Quick Add"])


@router.post(
    "/tasks/quick-add",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="AI Quick Add task (Section 3)",
)
@router.post(
    "/ai/tasks/quick-add",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="AI Quick Add task alias",
)
def quick_add_task_endpoint(payload: QuickAddRequest, db: Session = Depends(get_db)):
    """
    Parses free-text description and creates a real task row in database.
    Returns 201 Created on success, 422 Unprocessable Entity if project_id or body is invalid.
    """
    try:
        task = ai_service.create_task_from_quick_add(
            db,
            description=payload.description,
            project_id=payload.project_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return task
