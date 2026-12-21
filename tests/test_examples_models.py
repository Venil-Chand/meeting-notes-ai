from meeting_notes.examples import example_result, example_notes
from meeting_notes.models import MeetingNotes


def test_example_pricing_check_in():
    raw = example_result("Pricing check-in")
    notes = MeetingNotes.model_validate(raw)
    assert isinstance(notes, MeetingNotes)
    assert [(a.owner, a.deadline) for a in notes.action_items] == [("Priya", "Friday")]
    assert notes.decisions == []


def test_example_office_move():
    raw = example_result("Office move")
    notes = MeetingNotes.model_validate(raw)
    assert isinstance(notes, MeetingNotes)
    assert len(notes.decisions) == 1
    assert notes.decisions[0].text == "Move to the Harbour Street office in March"
    assert notes.action_items == []


def test_example_unknown_name():
    raw = example_result("Unknown")
    assert raw is None


def test_example_notes_returns_meetingnotes():
    n = example_notes("Pricing check-in")
    assert isinstance(n, MeetingNotes)
    assert [(a.owner, a.deadline) for a in n.action_items] == [("Priya", "Friday")] and n.decisions == []
