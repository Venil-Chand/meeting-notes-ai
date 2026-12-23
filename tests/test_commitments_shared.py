from meeting_notes.commitments import find_shared_commitments


def test_find_shared_commitments_basic():
    t = "Alex: We'll send the recap to the client. We will see.\nPriya: Will we need a room?"
    result = find_shared_commitments(t)
    assert len(result) == 1
    assert result[0] == {"task": "Send the recap to the client", "owner": "Unassigned", "quote": "We'll send the recap to the client."}


def test_find_shared_commitments_we_will():
    t = "Alex: We will review the budget.\nPriya: Great!"
    result = find_shared_commitments(t)
    assert len(result) == 1
    assert result[0]["task"] == "Review the budget"
    assert result[0]["owner"] == "Unassigned"


def test_find_shared_commitments_skip_questions():
    t = "Alex: We'll check if this works?\nPriya: Okay."
    result = find_shared_commitments(t)
    assert len(result) == 0
