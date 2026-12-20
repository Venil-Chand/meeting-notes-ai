from meeting_notes.owners import normalize_owner

def test_normalize_owner():
    assert normalize_owner("Priya") == "Priya"
    assert normalize_owner("  Priya ") == "Priya"
    assert normalize_owner(None) == "Unassigned"
    assert normalize_owner("") == "Unassigned"
    assert normalize_owner("someone") == "Unassigned"
    assert normalize_owner("Someone") == "Unassigned"
    assert normalize_owner("we") == "Unassigned"
    assert normalize_owner("the team") == "Unassigned"
    assert normalize_owner("TBD") == "Unassigned"
    assert normalize_owner("unknown") == "Unassigned"
