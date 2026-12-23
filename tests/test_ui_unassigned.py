from meeting_notes.ui_results import unassigned_message
from meeting_notes.models import MeetingNotes, ActionItem


def test_unassigned_message_single():
    notes = MeetingNotes(action_items=[ActionItem(task="a")])
    assert unassigned_message(notes) == "1 action item has no clear owner."


def test_unassigned_message_multiple():
    notes = MeetingNotes(action_items=[ActionItem(task="a"), ActionItem(task="b")])
    assert unassigned_message(notes) == "2 action items have no clear owner."


def test_unassigned_message_assigned():
    notes = MeetingNotes(action_items=[ActionItem(task="a", owner="Priya")])
    assert unassigned_message(notes) is None
