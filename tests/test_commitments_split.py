def test_t0127_r2():
    from meeting_notes.commitments import find_commitments
    got = find_commitments("Priya: I'll draft the agenda and book the room.")
    assert [c["task"] for c in got] == ["Draft the agenda", "Book the room"] and {c["owner"] for c in got} == {"Priya"}
    assert [c["task"] for c in find_commitments("Sam: I'll check salt and pepper stock.")] == ["Check salt and pepper stock"]
