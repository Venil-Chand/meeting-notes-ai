import pytest
from meeting_notes.quotes import normalize_for_match


def test_normalization_curly_quotes_and_dashes():
    """Test that curly quotes and dashes are converted correctly."""
    result = normalize_for_match("  I’ll  “Check”\n—now ")
    assert result == 'i\'ll "check" -now'


def test_normalization_empty_string():
    """Test that empty strings remain empty."""
    assert normalize_for_match("") == ""


def test_normalization_en_dash():
    """Test that en-dash is converted to hyphen."""
    result = normalize_for_match("A – B")
    assert result == "a - b"
