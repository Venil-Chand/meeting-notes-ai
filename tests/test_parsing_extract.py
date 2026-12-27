import pytest
from meeting_notes.parsing import extract_json_object


def test_simple_object():
    assert extract_json_object('{"a": 1}') == {"a": 1}


def test_chatty_text_with_code_fences():
    text = 'Here you go:\n```json\n{"summary": "ok", "items": [1, 2]}\n```\nThanks!'
    assert extract_json_object(text) == {"summary": "ok", "items": [1, 2]}


def test_no_json_raises_value_error():
    with pytest.raises(ValueError, match="JSON"):
        extract_json_object("no json at all")


def test_array_raises_value_error():
    with pytest.raises(ValueError, match="JSON"):
        extract_json_object("[1, 2, 3]")
