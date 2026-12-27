from meeting_notes.models import MeetingNotes


def test_warnings_default():
    notes = MeetingNotes()
    assert notes.warnings == []


def test_warnings_set():
    notes = MeetingNotes(warnings=["a"])
    assert notes.warnings == ["a"]


def test_warnings_are_unique_instances():
    n1 = MeetingNotes()
    n2 = MeetingNotes()
    assert n1.warnings is not n2.warnings
