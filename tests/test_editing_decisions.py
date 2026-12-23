import pytest
from meeting_notes.editing import lines_to_decisions, items_to_lines
from meeting_notes.models import Decision


def test_lines_to_decisions_with_previous():
    prev = [Decision(text="Launch on Tuesday", quote="We agreed to launch on Tuesday.")]
    out = lines_to_decisions("Launch on Tuesday\n\n  Keep the logo  \n", prev)
    assert [(d.text, d.quote) for d in out] == [("Launch on Tuesday", "We agreed to launch on Tuesday."), ("Keep the logo", "")]


def test_items_to_lines_and_roundtrip():
    items = [Decision(text="First"), Decision(text="Second")]
    lines = items_to_lines(items)
    assert lines == "First\nSecond"
    restored = lines_to_decisions(lines, [])
    assert [(d.text, d.quote) for d in restored] == [("First", ""), ("Second", "")]


def test_lines_to_decisions_empty_input():
    prev = [Decision(text="Existing", quote="Old quote")]
    result = lines_to_decisions("", prev)
    assert result == []
