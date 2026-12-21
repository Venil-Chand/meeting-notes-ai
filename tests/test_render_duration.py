import pytest
from meeting_notes.render import format_duration


def test_format_duration_under_minute():
    assert format_duration(4.26) == "4.3 s"


def test_format_duration_over_minute():
    assert format_duration(75) == "1 min 15 s"


def test_format_duration_hour():
    assert format_duration(3600) == "60 min 0 s"
