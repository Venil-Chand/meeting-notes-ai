from evaluation.cases import EvalCase
from evaluation.scoring import score_action_items
from meeting_notes.models import MeetingNotes


def test_t0209_06():
    case = EvalCase.model_validate({
        "name": "p",
        "transcript": "Priya: I'll check the pricing page by Friday.",
        "decisions": [],
        "open_questions": [],
        "action_items": [{"task_keywords": ["pricing", "page"], "owner": "Priya", "deadline": "Friday"}]
    })
    good = MeetingNotes(action_items=[{
        "task": "Check the pricing page",
        "owner": "Priya",
        "deadline": "Friday",
        "quote": "I'll check the pricing page by Friday."
    }])
    assert score_action_items(case, good) == {
        "action_items_expected": 1,
        "action_items_found": 1,
        "owner_correct": 1,
        "deadline_correct": 1,
        "extra_action_items": 0,
        "quotes_verified": 1,
        "quotes_total": 1
    }

    bad = score_action_items(case, MeetingNotes(action_items=[{
        "task": "Check the pricing page",
        "owner": "Alex"
    }]))
    assert (bad["owner_correct"], bad["deadline_correct"], bad["quotes_total"]) == (0, 0, 0)

    case = EvalCase.model_validate({
        "name": "two",
        "transcript": "Priya: I'll check the pricing page by Friday.\nSam: I'll send the slides tomorrow.",
        "decisions": [],
        "open_questions": [],
        "action_items": [
            {"task_keywords": ["pricing", "page"], "owner": "Priya", "deadline": "Friday"},
            {"task_keywords": ["slides"], "owner": "Sam", "deadline": "tomorrow"}
        ]
    })
    s = score_action_items(case, MeetingNotes(action_items=[
        {"task": "Send the slides", "owner": "Sam", "deadline": "tomorrow"},
        {"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday"},
        {"task": "Book a room", "owner": "Sam"}
    ]))
    got = (s["action_items_found"], s["owner_correct"], s["deadline_correct"], s["extra_action_items"])
    assert got == (2, 2, 2, 1), f"compare every expected item with the task that matches it, also when the notes have another order: found, owners, deadlines, extra = {got}"


def test_t0209_06_no_match():
    case = EvalCase.model_validate({
        "name": "empty",
        "transcript": "",
        "decisions": [],
        "open_questions": [],
        "action_items": []
    })
    notes = MeetingNotes(action_items=[])
    result = score_action_items(case, notes)
    assert result == {
        "action_items_expected": 0,
        "action_items_found": 0,
        "owner_correct": 0,
        "deadline_correct": 0,
        "extra_action_items": 0,
        "quotes_verified": 0,
        "quotes_total": 0
    }


def test_t0209_06_case_insensitive():
    case = EvalCase.model_validate({
        "name": "case",
        "transcript": "",
        "decisions": [],
        "open_questions": [],
        "action_items": [{"task_keywords": ["PRICING"], "owner": "priya", "deadline": "friday"}]
    })
    notes = MeetingNotes(action_items=[{
        "task": "Check the pricing page",
        "owner": "Priya",
        "deadline": "Friday"
    }])
    result = score_action_items(case, notes)
    assert result["action_items_found"] == 1
    assert result["owner_correct"] == 1
    assert result["deadline_correct"] == 1
