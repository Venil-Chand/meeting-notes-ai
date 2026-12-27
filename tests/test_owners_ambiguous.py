def test_t0128_04():
    from meeting_notes.owners import resolve_owner
    sp = ["Sam Lee", "Sam Patel", "Priya"]
    assert resolve_owner("Sam", sp) == "Unassigned"
    assert resolve_owner("sam patel", sp) == "Sam Patel" and resolve_owner("Priya", sp) == "Priya"
