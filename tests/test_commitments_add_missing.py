import pytest
from meeting_notes.commitments import add_missing_commitments
from meeting_notes.models import MeetingNotes


def test_add_missing_commitments_basic():
    """Test adding missing commitments from transcript."""
    t = "Priya: I'll check the pricing page by Friday.\nSam: I will send the slides tomorrow."
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}])
    
    out = add_missing_commitments(n, t)
    
    assert [(a.owner, a.task) for a in out.action_items] == [("Priya", "Check the pricing page"), ("Sam", "Send the slides tomorrow")]
    assert out.action_items[1].quote == "I will send the slides tomorrow." and out.action_items[1].deadline == "Not specified"
    assert len(n.action_items) == 1


def test_add_missing_commitments_no_duplicates():
    """Test that existing items are not duplicated."""
    t = "Priya: I'll check the pricing page by Friday.\nSam: I will send the slides tomorrow."
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}, 
                                                                            {"task": "Send the slides tomorrow", "owner": "Sam", "deadline": "Not specified", "quote": "I will send the slides tomorrow."}])
    
    out = add_missing_commitments(n, t)
    
    assert len(out.action_items) == 2


def test_add_missing_commitments_deep_copy():
    """Test that the returned notes is a deep copy."""
    t = "Priya: I'll check the pricing page by Friday.\nSam: I will send the slides tomorrow."
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}])
    
    out = add_missing_commitments(n, t)
    
    # Modify original notes
    n.action_items.append({"task": "New task", "owner": "Someone", "deadline": "Not specified", "quote": ""})
    
    # Original should have 2 items, output should still have 2
    assert len(n.action_items) == 2
    assert len(out.action_items) == 2
