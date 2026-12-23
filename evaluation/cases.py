"""Evaluation cases format and loading."""
import json
from pathlib import Path

from pydantic import BaseModel, Field


class ExpectedItem(BaseModel):
    """An action item with keywords, owner, and deadline."""
    task_keywords: list[str] = Field(default_factory=list)
    owner: str
    deadline: str


class EvalCase(BaseModel):
    """A validated evaluation case."""
    name: str
    transcript: str
    decisions: list[list[str]]
    action_items: list[ExpectedItem]
    open_questions: list[list[str]]


def load_cases(folder: str = 'evaluation/cases') -> list[EvalCase]:
    """Load all JSON cases from the given folder in name order."""
    path = Path(folder)
    files = sorted(path.glob('*.json'))
    return [EvalCase.model_validate(json.loads(p.read_text(encoding='utf-8'))) for p in files]
