from meeting_notes.examples import example_result, example_notes
from meeting_notes.models import MeetingNotes


def test_example_pricing_check_in_validates():
    n = example_result("Pricing check-in")
    assert isinstance(n, dict)
    MeetingNotes.model_validate(n)


def test_example_launch_planning_validates():
    n = example_result("Launch planning")
    assert isinstance(n, dict)
    MeetingNotes.model_validate(n)


def test_example_support_rota_validates():
    n = example_result("Support rota")
    assert isinstance(n, dict)
    MeetingNotes.model_validate(n)


def test_example_office_move_validates():
    n = example_result("Office move")
    assert isinstance(n, dict)
    MeetingNotes.model_validate(n)


def test_example_notes_returns_meeting_notes():
    n = example_notes("Pricing check-in")
    assert isinstance(n, MeetingNotes)
    assert [(a.owner, a.deadline) for a in n.action_items] == [("Priya", "Friday")] and n.decisions == []
