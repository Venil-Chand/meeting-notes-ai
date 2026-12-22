from meeting_notes.decisions import classify_statement


def test_deferral_phrases():
    """Test that phrases indicating no decision are classified as deferred."""
    assert classify_statement("We didn't decide on the budget.") == "deferred"
    assert classify_statement("No decision on the venue yet.") == "deferred"
    assert classify_statement("We haven't agreed on a date.") == "deferred"


def test_deferral_phrases_more():
    """Test additional deferral phrases."""
    assert classify_statement("Not decided on the timeline.") == "deferred"
    assert classify_statement("Still open for discussion.") == "deferred"


def test_decision_not_confused_with_deferral():
    """Ensure confirmed decisions are not misclassified as deferred."""
    assert classify_statement("We agreed to launch on Tuesday.") == "decision"
