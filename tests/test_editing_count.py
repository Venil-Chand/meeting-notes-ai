from meeting_notes.editing import count_changes
from meeting_notes.models import MeetingNotes


def test_t0202_r2():
    from meeting_notes.editing import count_changes
    from meeting_notes.models import MeetingNotes
    a = MeetingNotes(summary="x", action_items=[{"task": "t", "owner": "Priya"}])
    b = MeetingNotes(summary="y", action_items=[{"task": "t", "owner": "Sam", "deadline": "Friday"}])
    assert count_changes(a, a) == 0 and count_changes(a, b) == 3
