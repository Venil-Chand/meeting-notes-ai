from meeting_notes.prompts import SYSTEM_PROMPT


def test_system_prompt_contains_summary_rules():
    """Verify that the system prompt includes all required summary rules."""
    for phrase in ("at most 5 sentences", "Do not add", "uncertain", "undecided", "Unassigned"):
        assert phrase in SYSTEM_PROMPT, f"Phrase '{phrase}' missing from SYSTEM_PROMPT"


def test_system_prompt_summary_rules_paragraph_exists():
    """Verify that the summary rules paragraph exists with exact phrases."""
    required_phrases = [
        "Write at most 5 sentences.",
        "Do not add facts.",
        "Keep uncertain points uncertain.",
        "Say what was left undecided."
    ]
    for phrase in required_phrases:
        assert phrase in SYSTEM_PROMPT, f"Required phrase '{phrase}' missing from SYSTEM_PROMPT"


def test_system_prompt_structure():
    """Verify that the system prompt maintains its original structure."""
    assert "Answer with JSON only" in SYSTEM_PROMPT
    assert "summary" in SYSTEM_PROMPT
    assert "decisions" in SYSTEM_PROMPT
    assert "action_items" in SYSTEM_PROMPT
    assert "open_questions" in SYSTEM_PROMPT
