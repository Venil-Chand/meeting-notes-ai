import pytest
from meeting_notes.deadlines import normalize_deadline


def test_normalize_deadline_friday():
    assert normalize_deadline("Friday") == "Friday"


def test_normalize_deadline_by_friday():
    assert normalize_deadline("by Friday") == "Friday"


def test_normalize_deadline_next_friday():
    assert normalize_deadline("next Friday") == "next Friday"


def test_normalize_deadline_capitalized_next_friday():
    assert normalize_deadline("By next Friday") == "next Friday"


def test_normalize_deadline_none():
    assert normalize_deadline(None) == "Not specified"


def test_normalize_deadline_whitespace_only():
    assert normalize_deadline("   ") == "Not specified"


def test_normalize_deadline_on_monday():
    assert normalize_deadline("on Monday") == "Monday"


def test_normalize_deadline_in_july():
    assert normalize_deadline("in July") == "July"


def test_normalize_deadline_at_noon():
    assert normalize_deadline("at noon") == "noon"


def test_normalize_deadline_before_tuesday():
    assert normalize_deadline("before Tuesday") == "Tuesday"


def test_normalize_deadline_after_wednesday():
    assert normalize_deadline("after Wednesday") == "Wednesday"


def test_normalize_deadline_until_friday():
    assert normalize_deadline("until Friday") == "Friday"
