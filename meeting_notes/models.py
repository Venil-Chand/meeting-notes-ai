from pydantic import BaseModel, field_validator, model_validator

class ActionItem(BaseModel):
    task: str
    owner: str = "Unassigned"
    deadline: str = "Not specified"
    quote: str = ""

    @field_validator("owner")
    @classmethod
    def normalize_owner(cls, v: str) -> str:
        if not v or v.strip() == "":
            return "Unassigned"
        return v.strip()

    @field_validator("deadline")
    @classmethod
    def normalize_deadline(cls, v: str) -> str:
        if not v or v.strip() == "":
            return "Not specified"
        return v.strip()

    @model_validator(mode='after')
    def validate_task(self):
        if not self.task or self.task.strip() == "":
            raise ValueError("Task cannot be empty")
        return self
