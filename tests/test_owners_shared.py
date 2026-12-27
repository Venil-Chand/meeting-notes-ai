from meeting_notes.owners import normalize_owner


def test_normalize_shared_and():
    assert normalize_owner("Alex and Priya") == "Alex, Priya"


def test_normalize_shared_ampersand():
    assert normalize_owner("Alex & Priya") == "Alex, Priya"


def test_normalize_shared_comma_and():
    assert normalize_owner("Alex, Priya and Sam") == "Alex, Priya, Sam"


def test_normalize_vague_owners():
    assert normalize_owner("both of us") == "Unassigned"
