import pytest
from meeting_notes.parsing import extract_json_object


def test_extract_simple_json():
    """Test extraction of a simple JSON object."""
    assert extract_json_object('{"a": 1}') == {"a": 1}


def test_extract_json_with_text_and_fences():
    """Test extraction of JSON from text with markdown fences and surrounding text."""
    text = 'Here you go:\n```json\n{"summary": "ok", "items": [1, 2]}\n```\nThanks!'
    assert extract_json_object(text) == {"summary": "ok", "items": [1, 2]}


def test_extract_no_json_raises():
    """Test that text without JSON raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        extract_json_object("no json at all")
    assert "JSON" in str(exc_info.value)


def test_extract_array_raises():
    """Test that a JSON array (not object) raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        extract_json_object("[1, 2, 3]")
    assert "JSON" in str(exc_info.value)


def test_extract_incomplete_json_raises():
    """Test that incomplete JSON raises ValueError."""
    with pytest.raises(ValueError) as exc_info:
        extract_json_object('{"a": ')
    assert "JSON" in str(exc_info.value)
