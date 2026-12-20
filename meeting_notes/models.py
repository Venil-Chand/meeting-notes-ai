from typing import Optional
from pydantic import BaseModel, field_validator


class ActionItem(BaseModel):
    task: str
    owner: str = "Unassigned"
    deadline: str = "Not specified"
    quote: str = ""

    @field_validator("task")
    @classmethod
    def validate_task(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Task cannot be blank.")
        return v.strip()

    @field_validator("owner")
    @classmethod
    def validate_owner(cls, v: str) -> str:
        if not v.strip():
            return "Unassigned"
        return v.strip()

    @field_validator("deadline")
    @classmethod
    def validate_deadline(cls, v: str) -> str:
        if not v.strip():
            return "Not specified"
        return v.strip()
