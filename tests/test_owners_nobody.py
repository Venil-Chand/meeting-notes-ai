from meeting_notes.owners import normalize_owner, resolve_owner


def test_normalize_owner_vague_words():
    for value in ("Not specified", "not specified.", "Unspecified", "unassigned", "UNASSIGNED", 
                   "Not mentioned", "not stated", "Not assigned", "not given", "No owner", 
                   "no one", "null", "-", "?", "N/A", "None", None, "  "):
        assert normalize_owner(value) == "Unassigned", (value, normalize_owner(value))


def test_normalize_owner_keep_brackets_and_stops():
    for value, name in {"Priya (implied)": "Priya", "Priya Shah (Assumed)": "Priya Shah", 
                        "Sam (sales)": "Sam (sales)", "Alex and Priya (likely)": "Alex, Priya", 
                        "Noah": "Noah", "Sam T.": "Sam T."}.items():
        assert normalize_owner(value) == name, (value, normalize_owner(value))


def test_resolve_owner_with_vague_and_implied():
    assert resolve_owner("not specified", ["Priya Shah"]) == "Unassigned"
    assert resolve_owner("priya (implied)", ["Priya Shah", "Sam"]) == "Priya Shah"
