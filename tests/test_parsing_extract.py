import pytest
from meeting_notes.parsing import extract_json_object


def test_extract_simple_json():
    assert extract_json_object('{"a": 1}') == {"a": 1}


def test_extract_json_in_chatty_text():
    text = 'Here you go:\n```json\n{"summary": "ok", "items": [1, 2]}\n```\nThanks!'
    assert extract_json_object(text) == {"summary": "ok", "items": [1, 2]}


def test_extract_raises_on_no_json():
    with pytest.raises(ValueError, match="JSON"):
        extract_json_object("no json at all")


def test_extract_raises_on_array_only():
    with pytest.raises(ValueError, match="JSON"):
        extract_json_object("[1, 2, 3]")


def test_extract_raises_on_incomplete_json():
    with pytest.raises(ValueError, match="JSON"):
        extract_json_object('{"a": ')
