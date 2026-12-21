from meeting_notes.models import MeetingNotes


def test_is_empty_default():
    assert MeetingNotes().is_empty()


def test_is_empty_with_summary():
    assert not MeetingNotes(summary="x").is_empty()


def test_is_empty_with_open_questions():
    assert not MeetingNotes(open_questions=[{"text": "Why?"}]).is_empty()
