from meeting_notes.reconcile import apply_reassignments
from meeting_notes.models import ActionItem


def test_apply_reassignment_can_take_instead():
    """Test that 'can you take X instead?' followed by confirmation reassigns the task."""
    items = [
        ActionItem(task="Check the pricing page", owner="Priya"), 
        ActionItem(task="Check the FAQ", owner="Ben"), 
        ActionItem(task="Book a room", owner="Priya")
    ]
    
    t = "Priya: I'll check the pricing page.\nAlex: Sam, can you take the pricing check instead?\nSam: Sure."
    owners = [a.owner for a in apply_reassignments(items, t)]
    assert owners == ["Sam", "Ben", "Priya"], ("only the pricing task changes its owner", owners)


def test_apply_reassignment_can_take_instead_declined():
    """Test that 'can you take X instead?' without confirmation does not reassign."""
    items = [
        ActionItem(task="Check the pricing page", owner="Priya"), 
        ActionItem(task="Check the FAQ", owner="Ben"), 
        ActionItem(task="Book a room", owner="Priya")
    ]
    
    t2 = "Priya: I'll check the pricing page.\nAlex: Sam, can you take the pricing check instead?\nSam: Sorry, no time."
    assert [a.owner for a in apply_reassignments(items, t2)] == ["Priya", "Ben", "Priya"]


def test_apply_reassignment_can_take_instead_variations():
    """Test that various confirmation words work."""
    items = [
        ActionItem(task="Check the pricing page", owner="Priya"), 
        ActionItem(task="Check the FAQ", owner="Ben")
    ]
    
    t_okay = "Priya: I'll check the pricing page.\nAlex: Sam, can you take the pricing check instead?\nSam: Okay."
    owners_okay = [a.owner for a in apply_reassignments(items, t_okay)]
    assert owners_okay == ["Sam", "Ben"]
    
    t_of_course = "Priya: I'll check the pricing page.\nAlex: Sam, can you take the pricing check instead?\nSam: Of course."
    owners_of_course = [a.owner for a in apply_reassignments(items, t_of_course)]
    assert owners_of_course == ["Sam", "Ben"]
