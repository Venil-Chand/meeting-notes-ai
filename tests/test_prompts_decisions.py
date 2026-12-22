from meeting_notes.prompts import SYSTEM_PROMPT


def test_decision_rules_present():
    low = SYSTEM_PROMPT.lower()
    for phrase in ("suggestion", "rejected", "deferred", "explicitly", "unassigned"):
        assert phrase in low, phrase


def test_decision_rules_paragraph_exists():
    low = SYSTEM_PROMPT.lower()
    assert "decision rules" in low
    assert "only explicitly confirmed choices count as decisions" in low
