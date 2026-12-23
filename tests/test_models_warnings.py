from meeting_notes.models import MeetingNotes


def test_warnings_default():
    notes = MeetingNotes()
    assert notes.warnings == []


def test_warnings_set():
    notes = MeetingNotes(warnings=["a"])
    assert notes.warnings == ["a"]


def test_warnings_independent_instances():
    notes1 = MeetingNotes()
    notes2 = MeetingNotes()
    assert notes1.warnings is not notes2.warnings
