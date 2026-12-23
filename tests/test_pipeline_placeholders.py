from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


def test_clean_notes_removes_placeholder_action_items():
    n = MeetingNotes(action_items=[{"task": "N/A"}, {"task": "None"}, {"task": "-"}, {"task": "No action items"}])
    assert [a.task for a in clean_notes(n, "").action_items] == []


def test_clean_notes_keeps_valid_action_items():
    n = MeetingNotes(action_items=[{"task": "Book a room"}, {"task": "Call John"}])
    result = clean_notes(n, "")
    assert len(result.action_items) == 2
    assert [a.task for a in result.action_items] == ["Book a room", "Call John"]


def test_clean_notes_removes_placeholder_case_insensitive():
    n = MeetingNotes(action_items=[{"task": "n/a"}, {"task": "tbd"}, {"task": "TBD"}])
    assert [a.task for a in clean_notes(n, "").action_items] == []
