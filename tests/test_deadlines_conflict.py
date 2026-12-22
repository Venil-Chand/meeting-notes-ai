import pytest
from meeting_notes.deadlines import combine_deadlines


def test_combine_deadlines_conflicting():
    """Test that conflicting deadlines are reported as such."""
    assert combine_deadlines(["Friday", "Monday"]) == "Friday or Monday (conflicting)"


def test_combine_deadlines_single_unique():
    """Test that a single unique deadline is returned as-is."""
    assert combine_deadlines(["Friday", "friday", "Not specified"]) == "Friday"


def test_combine_deadlines_not_specified_or_empty():
    """Test that 'Not specified' or empty lists return 'Not specified'."""
    assert combine_deadlines(["Not specified"]) == "Not specified"
    assert combine_deadlines([]) == "Not specified"
