"""Tests for evaluation scoring."""
import pytest

from evaluation.cases import EvalCase
from evaluation.scoring import score_action_items
from meeting_notes.models import MeetingNotes


def test_score_action_items_good_match():
    """Test that a good match is scored correctly."""
    case = EvalCase.model_validate({
        "name": "p",
        "transcript": "Priya: I'll check the pricing page by Friday.",
        "decisions": [],
        "action_items": [{"task_keywords": ["pricing", "page"], "owner": "Priya", "deadline": "Friday"}],
        "open_questions": []
    })
    good = MeetingNotes(action_items=[{
        "task": "Check the pricing page",
        "owner": "Priya",
        "deadline": "Friday",
        "quote": "I'll check the pricing page by Friday."
    }])
    result = score_action_items(case, good)
    assert result == {
        "action_items_expected": 1,
        "action_items_found": 1,
        "owner_correct": 1,
        "deadline_correct": 1,
        "extra_action_items": 0,
        "quotes_verified": 1,
        "quotes_total": 1
    }


def test_score_action_items_bad_owner():
    """Test that a mismatched owner is scored correctly."""
    case = EvalCase.model_validate({
        "name": "p",
        "transcript": "Priya: I'll check the pricing page by Friday.",
        "decisions": [],
        "action_items": [{"task_keywords": ["pricing", "page"], "owner": "Priya", "deadline": "Friday"}],
        "open_questions": []
    })
    bad = MeetingNotes(action_items=[{
        "task": "Check the pricing page",
        "owner": "Alex"
    }])
    result = score_action_items(case, bad)
    assert (result["owner_correct"], result["deadline_correct"], result["quotes_total"]) == (0, 0, 0)


def test_score_action_items_extra_generated():
    """Test that extra generated items are counted correctly."""
    case = EvalCase.model_validate({
        "name": "p",
        "transcript": "Priya: I'll check the pricing page by Friday.",
        "decisions": [],
        "action_items": [{"task_keywords": ["pricing", "page"], "owner": "Priya", "deadline": "Friday"}],
        "open_questions": []
    })
    notes = MeetingNotes(action_items=[
        {
            "task": "Check the pricing page",
            "owner": "Priya",
            "deadline": "Friday",
            "quote": "I'll check the pricing page by Friday."
        },
        {
            "task": "Some extra task",
            "owner": "Someone",
            "deadline": "Never"
        }
    ])
    result = score_action_items(case, notes)
    assert result["action_items_expected"] == 1
    assert result["action_items_found"] == 1
    assert result["extra_action_items"] == 1


def test_score_action_items_no_quotes():
    """Test that quotes_total and quotes_verified are zero when no quotes exist."""
    case = EvalCase.model_validate({
        "name": "p",
        "transcript": "Priya: I'll check the pricing page by Friday.",
        "decisions": [],
        "action_items": [{"task_keywords": ["pricing", "page"], "owner": "Priya", "deadline": "Friday"}],
        "open_questions": []
    })
    notes = MeetingNotes(action_items=[{
        "task": "Check the pricing page",
        "owner": "Priya",
        "deadline": "Friday"
    }])
    result = score_action_items(case, notes)
    assert result["quotes_total"] == 0
    assert result["quotes_verified"] == 0
