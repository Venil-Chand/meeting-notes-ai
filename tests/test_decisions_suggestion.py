import pytest
from meeting_notes.decisions import is_suggestion


@pytest.mark.parametrize("text,expected", [
    ("Maybe we should redesign the website.", True),
    ("What if we moved the launch?", True),
    ("How about a blue logo?", True),
    ("We could hire a designer.", True),
    ("Perhaps we need more time.", True),
    ("We agreed to launch on Tuesday.", False),
    ("I'll check the pricing page by Friday.", False),
])
def test_is_suggestion(text, expected):
    assert is_suggestion(text) == expected


def test_is_suggestion_case_insensitive():
    assert is_suggestion("MAYBE WE SHOULD REDO THE SITE.") is True
    assert is_suggestion("What If We Moved The Launch?") is True
