import pytest
from meeting_notes.parsing import parse_notes, extract_json_object


def test_parse_notes_from_json_string():
    raw = 'Here are the notes:\n```json\n{"summary": "Pricing.", "decisions": [], "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I\'ll check the pricing page by Friday."}], "open_questions": []}\n```'
    n = parse_notes(raw)
    assert n.action_items[0].owner == "Priya" and n.summary == "Pricing."


def test_parse_notes_from_dict():
    data = {"summary": "x"}
    n = parse_notes(data)
    assert n.summary == "x"


def test_parse_notes_invalid_no_json():
    bad = "no json here"
    with pytest.raises(ValueError) as exc_info:
        parse_notes(bad)
    assert "meeting notes" in str(exc_info.value).lower()


def test_parse_notes_invalid_missing_fields():
    bad = '{"action_items": [{"task": ""}]}'
    with pytest.raises(ValueError) as exc_info:
        parse_notes(bad)
    assert "meeting notes" in str(exc_info.value).lower()


def test_parse_notes_invalid_array():
    bad = "[1, 2]"
    with pytest.raises(ValueError) as exc_info:
        parse_notes(bad)
    assert "meeting notes" in str(exc_info.value).lower()
