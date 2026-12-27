from meeting_notes.editing import lines_to_decisions, items_to_lines
from meeting_notes.models import Decision


def test_lines_to_decisions_with_previous():
    prev = [Decision(text="Launch on Tuesday", quote="We agreed to launch on Tuesday.")]
    out = lines_to_decisions("Launch on Tuesday\n\n  Keep the logo  \n", prev)
    assert [(d.text, d.quote) for d in out] == [("Launch on Tuesday", "We agreed to launch on Tuesday."), ("Keep the logo", "")]


def test_items_to_lines():
    decisions = [Decision(text="First"), Decision(text="Second")]
    result = items_to_lines(decisions)
    assert result == "First\nSecond"


def test_lines_to_decisions_empty_text():
    prev = [Decision(text="Existing", quote="Old quote")]
    out = lines_to_decisions("", prev)
    assert out == []
