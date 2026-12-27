import uuid
from pydantic import BaseModel, Field, field_validator


class ActionItem(BaseModel):
    task: str
    owner: str = 'Unassigned'
    deadline: str = 'Not specified'
    quote: str = ''
    id: str = Field(default_factory=lambda: uuid.uuid4().hex[:8])

    @field_validator('task')
    @classmethod
    def _task(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError('task must not be blank')
        return v

    @field_validator('owner', mode='before')
    @classmethod
    def _owner(cls, v) -> str:
        if v is None or not str(v).strip():
            return 'Unassigned'
        return str(v).strip()

    @field_validator('deadline', mode='before')
    @classmethod
    def _deadline(cls, v) -> str:
        if v is None or not str(v).strip():
            return 'Not specified'
        return str(v).strip()

    @field_validator('quote', mode='before')
    @classmethod
    def _quote(cls, v) -> str:
        if v is None:
            return ''
        return str(v).strip()


class Decision(BaseModel):
    text: str
    quote: str = ''

    @field_validator('text')
    @classmethod
    def _text(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError('text must not be blank')
        return v

    @field_validator('quote', mode='before')
    @classmethod
    def _quote(cls, v) -> str:
        if v is None:
            return ''
        return str(v).strip()


class OpenQuestion(BaseModel):
    text: str
    quote: str = ''

    @field_validator('text')
    @classmethod
    def _text(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError('text must not be blank')
        return v

    @field_validator('quote', mode='before')
    @classmethod
    def _quote(cls, v) -> str:
        if v is None:
            return ''
        return str(v).strip()


class MeetingNotes(BaseModel):
    summary: str = ''
    decisions: list[Decision] = []
    action_items: list[ActionItem] = []
    open_questions: list[OpenQuestion] = []
    not_decided: list[Decision] = []
    warnings: list[str] = []

    @field_validator('summary', mode='before')
    @classmethod
    def _summary(cls, v) -> str:
        if v is None:
            return ''
        return str(v).strip()
