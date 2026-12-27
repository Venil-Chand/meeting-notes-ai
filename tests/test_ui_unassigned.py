from meeting_notes.models import MeetingNotes
from meeting_notes.ui_results import unassigned_message


def test_unassigned_message_single():
    assert unassigned_message(MeetingNotes(action_items=[{"task": "a"}])) == "1 action item has no clear owner."


def test_unassigned_message_multiple():
    assert unassigned_message(MeetingNotes(action_items=[{"task": "a"}, {"task": "b"}])) == "2 action items have no clear owner."


def test_unassigned_message_assigned():
    assert unassigned_message(MeetingNotes(action_items=[{"task": "a", "owner": "Priya"}])) is None
