import pytest
from meeting_notes.render import results_sections


def test_results_sections_populated():
    notes = {
        "summary": "Priya will review pricing.",
        "decisions": [],
        "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "q"}],
        "open_questions": [{"text": "Should the website be redesigned?", "quote": "q"}]
    }
    s = results_sections(notes)
    assert [t for t, _ in s] == ["Summary", "Decisions", "Action items", "Open questions"]
    assert s[0][1] == ["Priya will review pricing."]
    assert s[1][1] == ["None recorded."]
    assert s[2][1] == ["Check the pricing page — Owner: Priya; Deadline: Friday"]
    assert s[3][1] == ["Should the website be redesigned?"]


def test_results_sections_all_empty():
    notes = {"summary": "", "decisions": [], "action_items": [], "open_questions": []}
    s = results_sections(notes)
    assert s[0][1] == ["None recorded."]
    assert s[1][1] == ["None recorded."]
    assert s[2][1] == ["None recorded."]
    assert s[3][1] == ["None recorded."]


def test_results_sections_summary_whitespace():
    notes = {"summary": "  ", "decisions": [], "action_items": [], "open_questions": []}
    s = results_sections(notes)
    # Whitespace-only summary becomes empty after strip, so it should show None recorded.
    assert s[0][1] == ["None recorded."]


def test_results_sections_multiple_action_items():
    notes = {
        "summary": "",
        "decisions": [],
        "action_items": [
            {"task": "Task A", "owner": "A", "deadline": "X"},
            {"task": "Task B", "owner": "B", "deadline": "Y"}
        ],
        "open_questions": []
    }
    s = results_sections(notes)
    assert len(s[2][1]) == 2
    assert s[2][1][0] == "Task A — Owner: A; Deadline: X"
    assert s[2][1][1] == "Task B — Owner: B; Deadline: Y"
