import pytest
from meeting_notes.deadlines import normalize_deadline


@pytest.mark.parametrize("value", [
    "None", "none.", "N/A", "n/a", "NA", "null", "TBD", "tbc",
    "Unknown", "unspecified", "not specified", "Not Specified",
    "Not mentioned", "not stated", "not given", "Not set",
    "No deadline", "no date", "-", "?"
])
def test_normalize_deadline_none(value: str):
    assert normalize_deadline(value) == "Not specified"


@pytest.mark.parametrize("value", [None, ""])
def test_normalize_deadline_empty(value):
    assert normalize_deadline(value) == "Not specified"


def test_normalize_deadline_removes_implied():
    assert normalize_deadline("today (implied)") == "today"


def test_normalize_deadline_keeps_other_brackets():
    assert normalize_deadline("Friday (15 March)") == "Friday (15 March)"
