import pytest
from meeting_notes.owners import clean_owners
from meeting_notes.models import MeetingNotes


def test_clean_owners_first_person_commitment():
    """Test that first-person commitments get the speaker as owner."""
    t = "Zoe: Someone should update the help page too.\nNora: We need to book a room.\nBen: I'll fix the printer.\nAna: Then I'll publish the page on Thursday."
    n = MeetingNotes(action_items=[
        {"task": "Update the help page", "quote": "Someone should update the help page too."}, 
        {"task": "Book a room", "quote": "We need to book a room."},
        {"task": "Fix the printer", "quote": "I'll fix the printer."}, 
        {"task": "Publish the page", "quote": "Then I'll publish the page on Thursday."}
    ])
    
    result = clean_owners(n, t)
    owners = [a.owner for a in result.action_items]
    
    assert owners == ["Unassigned", "Unassigned", "Ben", "Ana"]


def test_clean_owners_non_first_person_commitment():
    """Test that non-first-person quotes stay Unassigned."""
    t = "Zoe: Someone should update the help page too.\nNora: We need to book a room."
    n = MeetingNotes(action_items=[
        {"task": "Update the help page", "quote": "Someone should update the help page too."}, 
        {"task": "Book a room", "quote": "We need to book a room."}
    ])
    
    result = clean_owners(n, t)
    owners = [a.owner for a in result.action_items]
    
    assert owners == ["Unassigned", "Unassigned"]


def test_clean_owners_various_first_person_patterns():
    """Test various first-person commitment patterns."""
    # Test 'I will'
    t1 = "Ben: I will fix the printer."
    n1 = MeetingNotes(action_items=[{"task": "Fix printer", "quote": "I will fix the printer."}])
    result1 = clean_owners(n1, t1)
    assert result1.action_items[0].owner == "Ben"
    
    # Test 'I can'
    t2 = "Ana: I can publish the page."
    n2 = MeetingNotes(action_items=[{"task": "Publish page", "quote": "I can publish the page."}])
    result2 = clean_owners(n2, t2)
    assert result2.action_items[0].owner == "Ana"
    
    # Test 'I'm going to'
    t3 = "Zoe: I'm going to update the docs."
    n3 = MeetingNotes(action_items=[{"task": "Update docs", "quote": "I'm going to update the docs."}])
    result3 = clean_owners(n3, t3)
    assert result3.action_items[0].owner == "Zoe"
    
    # Test 'let me'
    t4 = "Nora: let me handle that."
    n4 = MeetingNotes(action_items=[{"task": "Handle task", "quote": "let me handle that."}])
    result4 = clean_owners(n4, t4)
    assert result4.action_items[0].owner == "Nora"
    
    # Test with prefix words like 'Then'
    t5 = "Ana: Then I'll publish the page."
    n5 = MeetingNotes(action_items=[{"task": "Publish", "quote": "Then I'll publish the page."}])
    result5 = clean_owners(n5, t5)
    assert result5.action_items[0].owner == "Ana"
    
    # Test with prefix words like 'Sure'
    t6 = "Ben: Sure, I'll do it."
    n6 = MeetingNotes(action_items=[{"task": "Do task", "quote": "Sure, I'll do it."}])
    result6 = clean_owners(n6, t6)
    assert result6.action_items[0].owner == "Ben"
