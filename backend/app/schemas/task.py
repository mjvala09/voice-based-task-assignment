from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator


class VoiceTaskRequest(BaseModel):
    transcript: str = Field(..., min_length=1, description="Spoken task transcript")


class ExtractedTask(BaseModel):
    title: Optional[str] = Field(
        default=None,
        description="Short, clear task title. Null if not specified.",
    )
    assignee_name: Optional[str] = Field(
        default=None,
        description="Name of the person assigned to the task. Null if not specified.",
    )
    description: Optional[str] = Field(
        default=None,
        description="Optional additional details about the task.",
    )
    priority: Literal["low", "medium", "high"] = Field(
        default="medium",
        description="Task priority: low, medium, or high. Defaults to medium.",
    )
    due_date: Optional[str] = Field(
        default=None,
        description="Due date in YYYY-MM-DD format, or null if not specified or ambiguous.",
    )

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, value: Optional[str]) -> Optional[str]:
        if value is None or value == "":
            return None
        try:
            date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("due_date must be in YYYY-MM-DD format") from exc
        return value


class Task(BaseModel):
    id: str
    title: str
    assignee_name: str
    description: Optional[str] = None
    priority: Literal["low", "medium", "high"] = "medium"
    due_date: Optional[str] = None
