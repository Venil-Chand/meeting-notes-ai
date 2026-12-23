from meeting_notes.quotes import verify_evidence
from meeting_notes.models import MeetingNotes


def test_action_item_quote_too_short():
    """Test that quotes with fewer than 3 words trigger a warning."""
    t = "Sam: Yes.\nPriya: I'll book the room today."
    n = MeetingNotes(action_items=[{"task": "Agree", "owner": "Sam", "quote": "Yes."}, {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room today."}])
    result = verify_evidence(n, t)
    assert result.warnings == ["Quote too short to support action item: Agree"]


def test_action_item_quote_long_enough():
    """Test that quotes with 3 or more words do not trigger a warning."""
    t = "Sam: I will definitely agree to the proposal.\nPriya: I'll book the room today."
    n = MeetingNotes(action_items=[{"task": "Agree", "owner": "Sam", "quote": "I will definitely agree to the proposal."}, {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room today."}])
    result = verify_evidence(n, t)
    assert result.warnings == []


def test_action_item_quote_missing():
    """Test that missing quotes still trigger a warning."""
    t = "Sam: Yes.\nPriya: I'll book the room today."
    n = MeetingNotes(action_items=[{"task": "Agree", "owner": "Sam", "quote": ""}, {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room today."}])
    result = verify_evidence(n, t)
    assert result.warnings == ["No supporting quote for action item: Agree"]


def test_action_item_quote_not_found():
    """Test that quotes not found in transcript still trigger a warning."""
    t = "Sam: Hello.\nPriya: I'll book the room today."
    n = MeetingNotes(action_items=[{"task": "Agree", "owner": "Sam", "quote": "Yes."}, {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room today."}])
    result = verify_evidence(n, t)
    assert result.warnings == ["Quote not found in the transcript for action item: Agree"]


def test_action_item_quote_too_short_not_found():
    """Test that short quotes not found still trigger a warning (not the too-short warning)."""
    t = "Sam: Hello.\nPriya: I'll book the room today."
    n = MeetingNotes(action_items=[{"task": "Agree", "owner": "Sam", "quote": "Yes."}, {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room today."}])
    result = verify_evidence(n, t)
    assert result.warnings == ["Quote not found in the transcript for action item: Agree"]
