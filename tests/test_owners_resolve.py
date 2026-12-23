from meeting_notes.owners import resolve_owner, normalize_owner


def test_resolve_owner_case_insensitive():
    sp = ["Alex", "Priya", "Sam Lee"]
    assert resolve_owner("priya", sp) == "Priya"
    assert resolve_owner("Priya S.", sp) == "Priya"


def test_resolve_owner_first_word_match():
    sp = ["Alex", "Priya", "Sam Lee"]
    assert resolve_owner("Sam", sp) == "Sam Lee"
    assert resolve_owner("Jordan", sp) == "Jordan"


def test_resolve_owner_vague_returns_unassigned():
    sp = ["Alex", "Priya", "Sam Lee"]
    assert resolve_owner("someone", sp) == "Unassigned"
