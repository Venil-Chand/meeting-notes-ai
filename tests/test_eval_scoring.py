"""Tests for evaluation scoring logic."""
import pytest

from evaluation.cases import EvalCase
from evaluation.scoring import score_case
from meeting_notes.models import MeetingNotes


def test_score_case_decisions_and_questions():
    """Test that score_case returns correct counts for decisions and questions."""
    case = EvalCase.model_validate({
        "name": "p",
        "transcript": "Priya: I'll check the pricing page by Friday.",
        "decisions": [],
        "open_questions": [["redesign"]],
        "action_items": [
            {"task_keywords": ["pricing", "page"], "owner": "Priya", "deadline": "Friday"}
        ]
    })

    notes = MeetingNotes(
        action_items=[
            {
                "task": "Check the pricing page",
                "owner": "Priya",
                "deadline": "Friday",
                "quote": "I'll check the pricing page by Friday."
            }
        ],
        open_questions=[{"text": "Redesign the website?"}],
        decisions=[{"text": "Redesign the site"}]
    )

    s = score_case(case, notes)

    # Expected values from the acceptance check
    assert (s["decisions_expected"], s["decisions_found"], s["false_decisions"],
            s["open_questions_expected"], s["open_questions_found"]) == (0, 0, 1, 1, 1)
    assert s["owner_correct"] == 1


def test_score_case_no_generated_items():
    """Test scoring when no items are generated."""
    case = EvalCase.model_validate({
        "name": "test",
        "transcript": "",
        "decisions": [],
        "open_questions": [],
        "action_items": []
    })

    notes = MeetingNotes()

    s = score_case(case, notes)

    assert s["action_items_expected"] == 0
    assert s["action_items_found"] == 0
    assert s["decisions_expected"] == 0
    assert s["decisions_found"] == 0
    assert s["false_decisions"] == 0
    assert s["open_questions_expected"] == 0
    assert s["open_questions_found"] == 0


def test_score_case_extra_generated_items():
    """Test scoring when there are extra generated items not in the case."""
    case = EvalCase.model_validate({
        "name": "test",
        "transcript": "",
        "decisions": [],
        "open_questions": [],
        "action_items": []
    })

    notes = MeetingNotes(
        action_items=[
            {"task": "Extra task", "owner": "Someone", "deadline": "Soon"}
        ]
    )

    s = score_case(case, notes)

    assert s["action_items_expected"] == 0
    assert s["action_items_found"] == 0
    assert s["extra_action_items"] == 1
