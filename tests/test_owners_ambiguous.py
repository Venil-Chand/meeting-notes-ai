from meeting_notes.owners import resolve_owner


def test_ambiguous_first_name():
    sp = ["Sam Lee", "Sam Patel", "Priya"]
    assert resolve_owner("Sam", sp) == "Unassigned"


def test_exact_match_takes_precedence():
    sp = ["Sam Patel", "Sam Lee", "Priya"]
    assert resolve_owner("sam patel", sp) == "Sam Patel"
    assert resolve_owner("Priya", sp) == "Priya"


def test_no_match_returns_original():
    sp = ["Alice", "Bob"]
    assert resolve_owner("Charlie", sp) == "Charlie"
