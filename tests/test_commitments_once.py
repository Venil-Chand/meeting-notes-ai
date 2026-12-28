from meeting_notes.commitments import add_missing_commitments
from meeting_notes.models import MeetingNotes


def test_add_missing_commitments_skips_duplicate_quote():
    """Test that a commitment is skipped if an existing item has the same quote (one contains the other)."""
    t = ("Mia: I'll ask Nina and let you know.\nKarl: I'll have them by the end of the month.\nPriya: I'll prepare the budget slides for Monday.\n"
         "Alex: Actually, I can take the slides, Priya.\nSam: I'll send the invoice today.")
    n = MeetingNotes(action_items=[{"task": "Find out whether the sales team can join the demo", "owner": "Mia", "quote": "I'll ask Nina and let you know."},
                                   {"task": "Get three quotes for a tent", "owner": "Karl", "deadline": "end of the month", "quote": "I'll have them by the end of the month."},
                                   {"task": "Prepare the budget slides", "owner": "Alex", "deadline": "Tuesday", "quote": "Actually, I can take the slides, Priya."}])
    added = [(a.owner, a.task) for a in add_missing_commitments(n, t).action_items[3:]]
    assert len(added) == 1 and added[0][0] == "Sam" and "invoice" in added[0][1], added


def test_add_missing_commitments_handles_owner_handover():
    """Test that a commitment is skipped if an item of another owner contains all of its key words."""
    two = MeetingNotes(action_items=[{"task": "Call the customers in Auckland", "owner": "Priya", "quote": "I'll call the customers in Auckland."}])
    owners = [a.owner for a in add_missing_commitments(two, "Priya: I'll call the customers in Auckland.\nSam: I'll call the customers in Wellington.").action_items]
    assert owners == ["Priya", "Sam"], ("Sam promised another task", owners)


def test_add_missing_commitments_same_owner_half_words():
    """Test that a commitment is skipped if an item of the same owner contains more than half of its key words."""
    t = "Alex: I'll prepare the budget slides for Monday.\n"
    n = MeetingNotes(action_items=[{"task": "Prepare the budget slides", "owner": "Alex", "quote": "I'll prepare the budget slides."}])
    result = add_missing_commitments(n, t)
    # The new commitment should be skipped because 'Prepare the budget slides' (same owner) contains more than half of key words
    assert len(result.action_items) == 1
