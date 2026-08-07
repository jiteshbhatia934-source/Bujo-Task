"""
Pydantic schemas for the AI Quick Add feature.

These schemas validate requests and responses for the
Quick Add API endpoint.
"""

from pydantic import BaseModel, Field


class QuickAddRequest(BaseModel):
	"""
	Request schema for Quick Add.

	Example:
	{
		"text": "Finish login API tomorrow assign Rahul high priority"
	}
	"""

	text: str = Field(
		...,
		min_length=3,
		description="Natural language description of a task."
	)


class QuickAddResponse(BaseModel):
	"""
	Response schema for Quick Add.
	"""

	success: bool = Field(
		...,
		description="Whether the task was created successfully."
	)

	message: str = Field(
		...,
		description="Status message."
	)

	task: dict = Field(
		default_factory=dict,
		description="Structured task generated from the input."
	)

