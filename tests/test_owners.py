from meeting_notes.owners import normalize_owner


def test_normalize_owner_valid_name():
    assert normalize_owner("Priya") == "Priya"


def test_normalize_owner_whitespace():
    assert normalize_owner("  Priya ") == "Priya"


def test_normalize_owner_vague_owners():
    for value in (None, "", "someone", "Someone", "we", "the team", "TBD", "unknown"):
        assert normalize_owner(value) == "Unassigned", value
