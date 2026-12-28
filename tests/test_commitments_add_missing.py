from meeting_notes.commitments import add_missing_commitments
from meeting_notes.models import MeetingNotes


def test_add_missing_commitments_finds_slides():
    t = "Priya: I'll check the pricing page by Friday.\nSam: I will send the slides tomorrow."
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}])
    out = add_missing_commitments(n, t)
    
    assert [(a.owner, a.task) for a in out.action_items] == [("Priya", "Check the pricing page"), ("Sam", "Send the slides tomorrow")]
    assert out.action_items[1].quote == "I will send the slides tomorrow." and out.action_items[1].deadline == "Not specified"
    assert len(n.action_items) == 1


def test_add_missing_commitments_same_owner_different_task():
    bank = MeetingNotes(action_items=[{"task": "Call the printer", "owner": "Priya", "quote": "I'll call the printer."}])
    found = [a.task for a in add_missing_commitments(bank, "Priya: I'll call the printer.\nPriya: I'll call the bank.").action_items]
    assert found == ["Call the printer", "Call the bank"], ("only half of the key words are the same, so it is another task", found)


def test_add_missing_commitments_empty_transcript():
    n = MeetingNotes(action_items=[])
    out = add_missing_commitments(n, "")
    assert len(out.action_items) == 0


def test_add_missing_commitments_no_model_import_error():
    # Ensure MeetingNotes is available in the module scope for type hints if needed
    from meeting_notes.models import MeetingNotes as MN
    assert MN is not None
