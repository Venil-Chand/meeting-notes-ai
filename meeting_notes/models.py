import re
from pydantic import BaseModel, field_validator


class ActionItem(BaseModel):
    task: str
    owner: str = 'Unassigned'
    deadline: str = 'Not specified'
    quote: str = ''

    @field_validator('task')
    @classmethod
    def _task(cls, v):
        v = v.strip()
        if not v:
            raise ValueError('task must not be blank')
        return v

    @field_validator('owner', mode='before')
    @classmethod
    def _owner(cls, v):
        if v is None or not str(v).strip():
            return 'Unassigned'
        return str(v).strip()

    @field_validator('deadline', mode='before')
    @classmethod
    def _deadline(cls, v):
        if v is None or not str(v).strip():
            return 'Not specified'
        return str(v).strip()

    @field_validator('quote', mode='before')
    @classmethod
    def _quote(cls, v):
        if v is None:
            return ''
        return str(v).strip()

    def key(self) -> tuple[str, str]:
        def norm(s: str) -> str:
            s = s.lower()
            s = re.sub(r'[^\w\s]', '', s)
            return ' '.join(s.split())
        return (norm(self.task), norm(self.owner))


class Decision(BaseModel):
    text: str
    quote: str = ''

    @field_validator('text')
    @classmethod
    def _text(cls, v):
        v = v.strip()
        if not v:
            raise ValueError('text must not be blank')
        return v

    @field_validator('quote', mode='before')
    @classmethod
    def _quote(cls, v):
        if v is None:
            return ''
        return str(v).strip()


class OpenQuestion(BaseModel):
    text: str
    quote: str = ''

    @field_validator('text')
    @classmethod
    def _text(cls, v):
        v = v.strip()
        if not v:
            raise ValueError('text must not be blank')
        return v

    @field_validator('quote', mode='before')
    @classmethod
    def _quote(cls, v):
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
    def _summary(cls, v):
        if v is None:
            return ''
        return str(v).strip()


class ActionItem(BaseModel):
    task: str
    owner: str = 'Unassigned'
    deadline: str = 'Not specified'
    quote: str = ''

    @field_validator('task')
    @classmethod
    def _task(cls, v):
        v = v.strip()
        if not v:
            raise ValueError('task must not be blank')
        return v

    @field_validator('owner', mode='before')
    @classmethod
    def _owner(cls, v):
        if v is None or not str(v).strip():
            return 'Unassigned'
        return str(v).strip()

    @field_validator('deadline', mode='before')
    @classmethod
    def _deadline(cls, v):
        if v is None or not str(v).strip():
            return 'Not specified'
        return str(v).strip()

    @field_validator('quote', mode='before')
    @classmethod
    def _quote(cls, v):
        if v is None:
            return ''
        return str(v).strip()

    def key(self) -> tuple[str, str]:
        def norm(s: str) -> str:
            s = s.lower()
            s = re.sub(r'[^\w\s]', '', s)
            return ' '.join(s.split())
        return (norm(self.task), norm(self.owner))


class Decision(BaseModel):
    text: str
    quote: str = ''

    @field_validator('text')
    @classmethod
    def _text(cls, v):
        v = v.strip()
        if not v:
            raise ValueError('text must not be blank')
        return v

    @field_validator('quote', mode='before')
    @classmethod
    def _quote(cls, v):
        if v is None:
            return ''
        return str(v).strip()


class OpenQuestion(BaseModel):
    text: str
    quote: str = ''

    @field_validator('text')
    @classmethod
    def _text(cls, v):
        v = v.strip()
        if not v:
            raise ValueError('text must not be blank')
        return v

    @field_validator('quote', mode='before')
    @classmethod
    def _quote(cls, v):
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
    def _summary(cls, v):
        if v is None:
            return ''
        return str(v).strip()

    def is_empty(self) -> bool:
        return not self.summary and not self.decisions and not self.action_items and not self.open_questions and not self.not_decided
