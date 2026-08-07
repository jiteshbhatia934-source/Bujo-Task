"""
Business logic for AI Quick Add per Section 3 specification.
Constructs LLM system/user prompt structure and uses Section 3 Task 3 mock parser.
"""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.ai.parser import parse_quick_add
from app.models.project import Project
from app.schemas.task import TaskCreate
from app.services import task_service


def create_task_from_quick_add(db: Session, description: str, project_id: int):
    """
    Create a task using AI Quick Add parser.
    Verifies project_id exists in database (raises ValueError if missing -> HTTP 422).
    """
    # 1. Verify project exists
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise ValueError(f"Project with id {project_id} does not exist.")

    # 2. System-role & User-role messaging structure per Section 3 Task 2
    system_prompt = (
        "You are an AI assistant parsing task descriptions. "
        "Extract title, priority ('low', 'medium', 'high'), and due_date_hint."
    )
    user_prompt = f"Parse task: {description}"

    # 3. Parse input using deterministic mock parser (Section 3 Task 3)
    parsed = parse_quick_add(description)

    # 4. Map priority to schema expectations ("low", "medium", "high")
    priority_val = parsed["priority"]

    # 5. Create payload
    payload = TaskCreate(
        title=parsed["title"],
        project_id=project_id,
        description=f"AI parsed from: '{description}'",
        status="Pending",
        priority=priority_val,
        due_date=parsed["due_date_hint"],
        user_id=None,
    )

    return task_service.create_task(db, payload)
