"""Business logic for AI Quick Add.

This module coordinates the `parser` with existing database services to
create a Task from a short natural-language string. It intentionally
keeps behaviour conservative: when an assignee or project cannot be
resolved, the task is still created but left unassigned or assigned to
the first available project.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Optional

from sqlalchemy.orm import Session

from app.ai.parser import parse_quick_add
from app.models.project import Project
from app.models.user import User
from app.schemas.task import TaskCreate
from app.services import task_service


_PRIORITY_MAP = {
    "urgent": "High",
    "high": "High",
    "medium": "Medium",
    "low": "Low",
}


def _parse_simple_due_date(phrase: Optional[str]) -> Optional[date]:
    if not phrase:
        return None
    ph = phrase.strip().lower()
    today = date.today()
    if ph == "today":
        return today
    if ph == "tomorrow":
        return today + timedelta(days=1)

    # weekday names: return next occurrence of that weekday
    weekdays = {
        "monday": 0,
        "tuesday": 1,
        "wednesday": 2,
        "thursday": 3,
        "friday": 4,
        "saturday": 5,
        "sunday": 6,
    }
    tokens = ph.split()
    for t in tokens:
        if t in weekdays:
            target = weekdays[t]
            days_ahead = (target - today.weekday() + 7) % 7
            if days_ahead == 0:
                days_ahead = 7
            return today + timedelta(days=days_ahead)

    # naive ISO date parse (YYYY-MM-DD)
    try:
        return datetime.fromisoformat(ph).date()
    except Exception:
        return None


def create_task_from_quick_add(db: Session, text: str, project_id: Optional[int] = None):
    """Create a Task from a short natural-language `text`.

    If `project_id` is omitted the service will attach the task to the
    first project found in the database. If an assignee name is present
    but no matching user exists, the task will be created unassigned.

    Returns the created Task ORM instance.
    """
    parsed = parse_quick_add(text or "")

    # Resolve project: use provided id or fallback to first project
    if project_id is None:
        proj = db.query(Project).first()
        if proj is None:
            raise ValueError("No project available to attach the quick-add task.")
        project_id = proj.id

    # Resolve user by name (case-insensitive substring match)
    user_id = None
    assignee = parsed.get("assignee")
    if assignee:
        user = (
            db.query(User)
            .filter(User.name.ilike(f"%{assignee}%"))
            .order_by(User.id)
            .first()
        )
        if user:
            user_id = user.id

    # Map priority
    priority_raw = parsed.get("priority")
    priority = _PRIORITY_MAP.get(priority_raw, "Medium")

    # Parse simple due_date phrases (today/tomorrow/weekday/ISO date)
    due_date = _parse_simple_due_date(parsed.get("due_date"))

    payload = TaskCreate(
        title=parsed.get("title") or text,
        project_id=project_id,
        description=None,
        status="Pending",
        priority=priority,
        due_date=due_date,
        user_id=user_id,
    )

    return task_service.create_task(db, payload)
