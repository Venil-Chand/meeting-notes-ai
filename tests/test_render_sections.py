import pytest
from meeting_notes.render import results_sections


def test_results_sections_with_data():
    notes = {
        "summary": "Priya will review pricing.",
        "decisions": [],
        "action_items": [
            {"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "q"}
        ],
        "open_questions": [{"text": "Should the website be redesigned?", "quote": "q"}],
    }
    s = results_sections(notes)
    assert [t for t, _ in s] == ["Summary", "Decisions", "Action items", "Open questions"]
    assert s[0][1] == ["Priya will review pricing."]
    assert s[1][1] == ["None recorded."]
    assert s[2][1] == ["Check the pricing page — Owner: Priya; Deadline: Friday"]
    assert s[3][1] == ["Should the website be redesigned?"]


def test_results_sections_all_empty():
    notes = {
        "summary": "",
        "decisions": [],
        "action_items": [],
        "open_questions": [],
    }
    s = results_sections(notes)
    assert s[0][1] == ["None recorded."]


def test_results_sections_with_multiple_decisions():
    notes = {
        "summary": "",
        "decisions": [{"text": "We will use the blue theme."}, {"text": "Launch on Monday."}],
        "action_items": [],
        "open_questions": [],
    }
    s = results_sections(notes)
    assert s[1][1] == ["We will use the blue theme.", "Launch on Monday."]


def test_results_sections_with_multiple_action_items():
    notes = {
        "summary": "",
        "decisions": [],
        "action_items": [
            {"task": "A", "owner": "X", "deadline": "Y"},
            {"task": "B", "owner": "Z", "deadline": "W"},
        ],
        "open_questions": [],
    }
    s = results_sections(notes)
    assert len(s[2][1]) == 2


def test_results_sections_with_multiple_open_questions():
    notes = {
        "summary": "",
        "decisions": [],
        "action_items": [],
        "open_questions": [
            {"text": "Q1"},
            {"text": "Q2"},
        ],
    }
    s = results_sections(notes)
    assert s[3][1] == ["Q1", "Q2"]
