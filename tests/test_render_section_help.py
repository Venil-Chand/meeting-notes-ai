import pytest
from meeting_notes.render import SECTION_HELP


def test_section_help_keys():
    assert set(SECTION_HELP) == {"Summary", "Decisions", "Action items", "Open questions"}


def test_section_help_decisions_open_questions():
    assert "confirmed" in SECTION_HELP["Decisions"]
    assert "unresolved" in SECTION_HELP["Open questions"]


def test_section_help_action_items():
    assert "Unassigned" in SECTION_HELP["Action items"]
    assert "Not specified" in SECTION_HELP["Action items"]
