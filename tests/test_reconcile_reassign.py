from meeting_notes.reconcile import apply_reassignments, best_matches
from meeting_notes.models import ActionItem


def test_best_matches_simple():
    items = [ActionItem(task="Check the pricing page", owner="Priya")]
    assert best_matches(items, "pricing check") == [0]


def test_best_matches_no_match():
    items = [ActionItem(task="Check the FAQ", owner="Ben")]
    assert best_matches(items, "lunch") == []


def test_apply_reassignments_simple():
    t = "Priya: I'll check the pricing page by Friday.\nAlex: Actually, Sam will take the pricing check instead."
    items = [ActionItem(task="Check the pricing page", owner="Priya"), 
             ActionItem(task="Check the FAQ", owner="Ben"), 
             ActionItem(task="Book a room", owner="Priya")]
    
    found = [(a.task, a.owner) for a in apply_reassignments(items, t)]
    assert found == [("Check the pricing page", "Sam"), ("Check the FAQ", "Ben"), ("Book a room", "Priya")]
    assert items[0].owner == "Priya"


def test_apply_reassignments_no_change():
    t = "Priya: I'll check the pricing page by Friday."
    items = [ActionItem(task="Check the pricing page", owner="Priya"), 
             ActionItem(task="Check the FAQ", owner="Ben")]
    
    found = [(a.task, a.owner) for a in apply_reassignments(items, t)]
    assert found == [("Check the pricing page", "Priya"), ("Check the FAQ", "Ben")]
