from meeting_notes.owners import resolve_owner


def test_resolve_owner_capitalises_lowercase():
    assert resolve_owner("jordan", ["Alex"]) == "Jordan"
    assert resolve_owner("mary ann", ["Alex"]) == "Mary Ann"


def test_resolve_owner_keeps_mixed_case():
    assert resolve_owner("McKay", ["Alex"]) == "McKay"


def test_resolve_owner_capitalises_with_speakers():
    speakers = ["Jordan Smith", "Mary Ann Doe"]
    assert resolve_owner("jordan smith", speakers) == "Jordan Smith"
    assert resolve_owner("mary ann doe", speakers) == "Mary Ann Doe"
