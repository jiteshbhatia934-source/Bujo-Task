"""
Pydantic schemas for the AI Quick Add feature per Section 3 specification.
"""

from pydantic import BaseModel, Field, field_validator


class QuickAddRequest(BaseModel):
    """
    Request schema for Quick Add.
    Requires `description` (free text) and `project_id` (integer ID).
    """

    description: str = Field(
        ...,
        description="Free text natural language sentence describing the task",
        examples=["Finish the report next Friday, it's urgent"],
    )

    project_id: int = Field(
        ...,
        gt=0,
        description="ID of the existing project this task belongs to",
        examples=[1],
    )

    @field_validator("description")
    @classmethod
    def validate_description_not_none(cls, v: str) -> str:
        if v is None:
            raise ValueError("Description cannot be null")
        return v


class QuickAddResponse(BaseModel):
    """
    Response schema for Quick Add — returns 201 Created on success.
    """

    id: int
    title: str
    description: str | None = None
    status: str = "todo"
    priority: str = "medium"
    due_date: str | None = None
    project_id: int
    user_id: int | None = None
