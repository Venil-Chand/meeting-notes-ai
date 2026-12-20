import pytest
from meeting_notes.jsontext import extract_json_object


def test_extract_simple_json():
    """Test extraction of a simple JSON object."""
    assert extract_json_object('{"a": 1}') == {"a": 1}


def test_extract_json_in_markdown_fences():
    """Test extraction of JSON wrapped in markdown code fences with chatter."""
    text = 'Here you go:\n```json\n{"summary": "ok", "items": [1, 2]}\n```\nThanks!'
    assert extract_json_object(text) == {"summary": "ok", "items": [1, 2]}


def test_extract_fails_on_no_json():
    """Test that ValueError is raised when no JSON is present."""
    with pytest.raises(ValueError) as exc_info:
        extract_json_object("no json at all")
    assert "JSON" in str(exc_info.value)


def test_extract_fails_on_invalid_json_syntax():
    """Test that ValueError is raised for invalid JSON syntax including arrays and incomplete objects."""
    bad_cases = [
        "[1, 2, 3]",  
        '{"a": ',     
    ]
    
    for bad in bad_cases:
        with pytest.raises(ValueError) as exc_info:
            extract_json_object(bad)
        assert "JSON" in str(exc_info.value)
