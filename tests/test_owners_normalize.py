from meeting_notes.owners import normalize_owner


def test_normalizes_valid_names():
    assert normalize_owner("Priya") == "Priya"
    assert normalize_owner("  Priya  ") == "Priya"


def test_returns_unassigned_for_vague_or_missing():
    for value in (None, "", "someone", "Somebody", "we", "the team", "everyone", "TBD", "unknown", "N/A", "they", "he", "she", "you", "both of us"):
        assert normalize_owner(value) == "Unassigned", f"Expected 'Unassigned' for input: {value!r}"


def test_case_insensitive_vague():
    assert normalize_owner("SOMEONE") == "Unassigned"
    assert normalize_owner("We") == "Unassigned"
