def test_t0127_05():
    from meeting_notes.commitments import find_shared_commitments
    t = "Alex: We'll send the recap to the client. We will see.\nPriya: Will we need a room?"
    got = find_shared_commitments(t)
    assert [c["task"] for c in got] == ["Send the recap to the client"], ("only this one is a task; 'We will see' is none", [c["task"] for c in got])
    assert got == [{"task": "Send the recap to the client", "owner": "Unassigned", "quote": "We'll send the recap to the client."}], got
    assert find_shared_commitments("Sam: We will ... We'll think about it. We'll go with green. We will need a room.") == [], "only the clear task verbs count"
    assert [c["task"] for c in find_shared_commitments("Ben: We will print the banner this week.\nKim: We'll ask the hall. We'll invite the neighbours!")] == ["Print the banner this week", "Ask the hall", "Invite the neighbours"]
    some = find_shared_commitments("Nina: Somebody should order a new headset for the desk.\nOmar: Someone needs to call the bank! Someone should have asked me. Somebody has to book the hall?")
    assert [(c["task"], c["owner"]) for c in some] == [("Order a new headset for the desk", "Unassigned"), ("Call the bank", "Unassigned")], some
