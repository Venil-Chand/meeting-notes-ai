import pytest

from meeting_notes.models import MeetingNotes
from meeting_notes.reconcile import reconcile_notes


def test_reconcile_full_chain():
    """Test the full reconciliation chain with corrections, reassignments, withdrawals, and deduplication."""
    t = ("Priya: I'll check the pricing page by Friday.\n"
         "Priya: Sorry, I meant the FAQ page, not the pricing page.\n"
         "Alex: Actually, Sam will take the FAQ check instead.\n"
         "Sam: I'll book the room.\n"
         "Alex: Never mind the room, it's booked.")
    
    n = MeetingNotes(action_items=[
        {"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."},
        {"task": "Book the room", "owner": "Sam", "quote": "I'll book the room."},
        {"task": "Check the pricing page", "owner": "Priya", "quote": ""}
    ])
    
    result = reconcile_notes(n, t)
    assert [(a.task, a.owner, a.deadline) for a in result.action_items] == [("Check the FAQ page", "Sam", "Friday")]


def test_reconcile_no_transcript():
    """Test reconciliation with empty transcript - should only deduplicate."""
    n = MeetingNotes(action_items=[
        {"task": "Do something", "owner": "Alice", "deadline": "Soon"},
        {"task": "Do something", "owner": "Alice", "deadline": "Soon"}
    ])
    
    result = reconcile_notes(n, "")
    assert len(result.action_items) == 1
    assert result.action_items[0].task == "Do something"


def test_reconcile_empty_notes():
    """Test reconciliation with empty notes."""
    n = MeetingNotes(action_items=[])
    
    result = reconcile_notes(n, "Some transcript")
    assert len(result.action_items) == 0
