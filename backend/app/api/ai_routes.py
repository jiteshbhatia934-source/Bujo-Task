from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.schemas.quick_add import QuickAddRequest, QuickAddResponse
from app.database.session import get_db
from app.ai import service as ai_service

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/tasks/quick-add", response_model=QuickAddResponse)
def quick_add_task(payload: QuickAddRequest, db: Session = Depends(get_db)):
    try:
        task = ai_service.create_task_from_quick_add(db, payload.text)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    return QuickAddResponse(success=True, message="Task created successfully", task={
        "id": task.id,
        "title": task.title,
        "project_id": task.project_id,
        "user_id": task.assigned_user_id,
        "priority": task.priority.value if task.priority else None,
        "due_date": task.due_date.isoformat() if task.due_date else None,
    })
