
from meeting_notes.owners import resolve_owner


def test_resolve_owner_capitalises_all_lowercase():
    """Test that all-lowercase unknown names are capitalised."""
    assert resolve_owner("jordan", ["Alex"]) == "Jordan"
    assert resolve_owner("mary ann", ["Alex"]) == "Mary Ann"


def test_resolve_owner_preserves_mixed_case():
    """Test that mixed-case names stay as written."""
    assert resolve_owner("McKay", ["Alex"]) == "McKay"


def test_resolve_owner_with_known_speaker():
    """Test that known speakers are returned correctly regardless of case."""
    assert resolve_owner("alex", ["Alex"]) == "Alex"
    assert resolve_owner("ALEX", ["Alex"]) == "Alex"
