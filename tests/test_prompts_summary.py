from meeting_notes.prompts import SYSTEM_PROMPT


def test_system_prompt_contains_summary_rules():
    """Ensure the summary rules are present in the system prompt."""
    for phrase in ("at most 5 sentences", "Do not add", "uncertain", "undecided", "Unassigned"):
        assert phrase in SYSTEM_PROMPT, f"Missing phrase: {phrase}"


def test_system_prompt_exact_phrases():
    """Check that exact phrases are present with correct casing."""
    assert "Write at most 5 sentences." in SYSTEM_PROMPT
    assert "Do not add facts." in SYSTEM_PROMPT
    assert "Keep uncertain points uncertain." in SYSTEM_PROMPT
    assert "Say what was left undecided." in SYSTEM_PROMPT


def test_system_prompt_structure():
    """Verify the system prompt has both general rules and summary rules."""
    assert "Answer with JSON only" in SYSTEM_PROMPT
    assert "Summary rules:" in SYSTEM_PROMPT
