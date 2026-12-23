import pytest
from meeting_notes.deadlines import normalize_deadline


def test_simple_day():
    assert normalize_deadline("Friday") == "Friday"


def test_by_prefix():
    assert normalize_deadline("by Friday") == "Friday"
    assert normalize_deadline("By next Friday.") == "next Friday"


def test_whitespace_and_trailing_dot():
    assert normalize_deadline("  end   of day ") == "end of day"
    assert normalize_deadline(None) == "Not specified"
    assert normalize_deadline("   ") == "Not specified"
