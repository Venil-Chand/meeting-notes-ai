import json
from pathlib import Path

from pydantic import BaseModel, field_validator


class ExpectedItem(BaseModel):
    task_keywords: list[str]
    owner: str
    deadline: str


class EvalCase(BaseModel):
    name: str
    transcript: str
    decisions: list[list[str]]
    action_items: list[ExpectedItem]
    open_questions: list[list[str]]

    @classmethod
    def join_topics(cls, value):
        if isinstance(value, dict):
            return '\n'.join(line for lines in value.values() for line in lines)
        return value

    @field_validator('transcript', mode='before')
    @classmethod
    def validate_transcript(cls, value):
        return cls.join_topics(value)


def load_cases(folder: str = "evaluation/cases") -> list[EvalCase]:
    path = Path(folder)
    if not path.exists():
        path.mkdir(parents=True, exist_ok=True)
    cases = []
    for p in sorted(path.glob("*.json")):
        cases.append(EvalCase.model_validate(json.loads(p.read_text(encoding="utf-8"))))
    return cases
