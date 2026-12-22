import pytest

from meeting_notes.parsing import parse_notes


def test_parse_string_decisions_and_questions():
    """Test that plain strings in decisions and open_questions are coerced to dicts."""
    raw = '{"decisions": ["Ship v2 on Monday"], "open_questions": ["Who owns QA?"], "action_items": [{"task": "Write tests", "owner": null, "deadline": null, "quote": null}]}'
    n = parse_notes(raw)
    
    assert n.summary == ""
    assert n.decisions[0].text == "Ship v2 on Monday"
    assert n.decisions[0].quote == ""
    assert n.open_questions[0].text == "Who owns QA?"
    assert (n.action_items[0].owner, n.action_items[0].deadline) == ("Unassigned", "Not specified")


def test_parse_null_lists():
    """Test that null lists are coerced to empty lists."""
    raw = '{"action_items": null, "decisions": null}'
    n = parse_notes(raw)
    
    assert n.action_items == []
    assert n.decisions == []


def test_parse_mixed_list_with_string_and_dict():
    """Test that a list with both strings and dicts is handled correctly."""
    raw = '{"decisions": ["Plain string", {"text": "Already a dict"}], "open_questions": ["Another plain"]}'
    n = parse_notes(raw)
    
    assert n.decisions[0].text == "Plain string"
    assert n.decisions[1].text == "Already a dict"
    assert n.open_questions[0].text == "Another plain"
