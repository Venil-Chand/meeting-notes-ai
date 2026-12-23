"""Tests for evaluation cases format."""
import json
import tempfile
from pathlib import Path

import pytest

from evaluation.cases import EvalCase, ExpectedItem, load_cases


def test_eval_case_validation():
    """Test that an EvalCase can be validated from a dict."""
    case = {
        "name": "demo",
        "transcript": "Priya: I'll check the pricing page by Friday.",
        "decisions": [["launch", "tuesday"]],
        "open_questions": [["redesign"]],
        "action_items": [
            {"task_keywords": ["pricing", "page"], "owner": "Priya", "deadline": "Friday"}
        ]
    }
    c = EvalCase.model_validate(case)
    assert isinstance(c.action_items[0], ExpectedItem)
    assert c.action_items[0].owner == "Priya"


def test_load_cases_order():
    """Test that load_cases returns cases in alphabetical order by name."""
    with tempfile.TemporaryDirectory() as d:
        for name in ("b.json", "a.json"):
            Path(d, name).write_text(
                json.dumps({**{"name": name[0]}, "transcript": "", "decisions": [], "action_items": [], "open_questions": []}),
                encoding="utf-8"
            )
        cases = load_cases(d)
        assert [x.name for x in cases] == ["a", "b"]


def test_load_cases_empty_folder():
    """Test that load_cases returns an empty list when the folder has no JSON files."""
    with tempfile.TemporaryDirectory() as d:
        cases = load_cases(d)
        assert cases == []
