from meeting_notes.commitments import find_shared_commitments

def test_find_shared_commitments_we_will_send():
    t = "Alex: We'll send the recap to the client. We will see.\nPriya: Will we need a room?"
    got = find_shared_commitments(t)
    assert [c["task"] for c in got] == ["Send the recap to the client"], ("only this one is a task; 'We will see' is none", [c["task"] for c in got])
    assert got == [{"task": "Send the recap to the client", "owner": "Unassigned", "quote": "We'll send the recap to the client."}], got

def test_find_shared_commitments_no_match():
    assert find_shared_commitments("Sam: We will ... We'll think about it. We'll go with green. We will need a room.") == [], "only the clear task verbs count"

def test_find_shared_commitments_somebody_someone():
    some = find_shared_commitments("Nina: Somebody should order a new headset for the desk.\nOmar: Someone needs to call the bank! Someone should have asked me. Somebody has to book the hall?")
    assert [(c["task"], c["owner"]) for c in some] == [("Order a new headset for the desk", "Unassigned"), ("Call the bank", "Unassigned")], some

def test_find_shared_commitments_we_will_print():
    result = find_shared_commitments("Ben: We will print the banner this week.\nKim: We'll ask the hall. We'll invite the neighbours!")
    assert [c["task"] for c in result] == ["Print the banner this week", "Ask the hall", "Invite the neighbours"]
