import pytest
from meeting_notes.owners import normalize_owner


def test_normalize_owner_valid_name():
    assert normalize_owner("Priya") == "Priya"


def test_normalize_owner_with_whitespace():
    assert normalize_owner("  Priya ") == "Priya"


@pytest.mark.parametrize("value", [None, "", "someone", "Someone", "we", "the team", "TBD", "unknown"])
def test_normalize_owner_vague_or_empty(value):
    assert normalize_owner(value) == "Unassigned"
