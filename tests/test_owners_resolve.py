from meeting_notes.owners import resolve_owner, normalize_owner


def test_resolve_owner_case_insensitive():
    sp = ["Alex", "Priya", "Sam Lee"]
    assert resolve_owner("priya", sp) == "Priya"
    assert resolve_owner("Priya S.", sp) == "Priya"


def test_resolve_owner_first_word_match():
    sp = ["Alex", "Priya", "Sam Lee"]
    assert resolve_owner("Sam", sp) == "Sam Lee"
    assert resolve_owner("Jordan", sp) == "Jordan"


def test_resolve_owner_vague_owners():
    sp = ["Alex", "Priya", "Sam Lee"]
    assert resolve_owner("someone", sp) == "Unassigned"
    assert normalize_owner(None) == "Unassigned"
    assert normalize_owner("") == "Unassigned"
    assert normalize_owner("  ") == "Unassigned"


def test_resolve_owner_unknown_name():
    sp = ["Alex", "Priya", "Sam Lee"]
    assert resolve_owner("Unknown Person", sp) == "Unknown Person"
