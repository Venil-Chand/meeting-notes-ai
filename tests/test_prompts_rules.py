from meeting_notes.prompts import SYSTEM_PROMPT


def test_system_prompt_contains_required_phrases():
    for phrase in ("Unassigned", "Not specified", "exact words", "confirmed", "JSON", "next Friday"):
        assert phrase in SYSTEM_PROMPT, phrase


def test_system_prompt_structure():
    assert isinstance(SYSTEM_PROMPT, str)
    assert len(SYSTEM_PROMPT) > 0


def test_system_prompt_json_instruction():
    assert "JSON only" in SYSTEM_PROMPT or "Answer with JSON only" in SYSTEM_PROMPT
