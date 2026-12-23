from meeting_notes.owners import owner_counts
from meeting_notes.models import MeetingNotes, ActionItem


def test_owner_counts_basic():
    n = MeetingNotes(action_items=[
        ActionItem(task="a", owner="Priya"),
        ActionItem(task="b"),  # Unassigned by default
        ActionItem(task="c", owner="Priya")
    ])
    result = owner_counts(n)
    assert list(result.items()) == [("Priya", 2), ("Unassigned", 1)]


def test_owner_counts_ordering():
    n = MeetingNotes(action_items=[
        ActionItem(task="a", owner="Alice"),
        ActionItem(task="b", owner="Bob"),
        ActionItem(task="c", owner="alice"),  # Should be treated as same person? No, different case.
        ActionItem(task="d", owner="bob")
    ])
    result = owner_counts(n)
    # Alice and alice are different owners unless normalized, but here they are distinct strings
    assert list(result.items()) == [("Alice", 1), ("alice", 1), ("Bob", 1), ("bob", 1)]


def test_owner_counts_empty():
    n = MeetingNotes(action_items=[])
    result = owner_counts(n)
    assert result == {}
