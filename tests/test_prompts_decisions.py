from meeting_notes.prompts import SYSTEM_PROMPT


def test_system_prompt_contains_decision_rules():
    """Verify that the system prompt includes all required decision rule phrases."""
    low = SYSTEM_PROMPT.lower()
    
    # Check for key phrases related to decision rules
    assert "suggestion" in low, "Missing 'suggestion' in SYSTEM_PROMPT"
    assert "rejected" in low, "Missing 'rejected' in SYSTEM_PROMPT"
    assert "deferred" in low, "Missing 'deferred' in SYSTEM_PROMPT"
    assert "explicitly" in low, "Missing 'explicitly' in SYSTEM_PROMPT"
    
    # Check for placeholder values mentioned in the prompt
    assert "unassigned" in low, "Missing 'unassigned' in SYSTEM_PROMPT"
    assert "settles" in low, "Missing 'settles' in SYSTEM_PROMPT"
    
    # Check for specific examples provided in the rules
    assert "no, we keep the old logo" in low, "Missing example 'No, we keep the old logo'"
    assert "good, tuesday it is" in low, "Missing example 'Good, Tuesday it is'"


def test_system_prompt_structure():
    """Verify that the system prompt maintains its basic structure."""
    # Check that required keys are mentioned
    assert "summary" in SYSTEM_PROMPT.lower()
    assert "decisions" in SYSTEM_PROMPT.lower()
    assert "action_items" in SYSTEM_PROMPT.lower()
    assert "open_questions" in SYSTEM_PROMPT.lower()


def test_system_prompt_rules_preserved():
    """Verify that earlier rules are preserved when adding decision rules."""
    low = SYSTEM_PROMPT.lower()
    
    # Check for content rules
    assert "use 'unassigned' for unclear owners" in low or "use unassigned for unclear owners" in low
    assert "not specified" in low
    assert "relative deadlines" in low
    
    # Check for summary rules
    assert "write at most 5 sentences" in low or "write at most five sentences" in low
    assert "do not add facts" in low
