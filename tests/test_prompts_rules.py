from meeting_notes.prompts import SYSTEM_PROMPT


def test_system_prompt_contains_required_phrases():
    for phrase in ("Unassigned", "Not specified", "exact words", "confirmed", "JSON", "next Friday"):
        assert phrase in SYSTEM_PROMPT, phrase


def test_system_prompt_structure():
    assert isinstance(SYSTEM_PROMPT, str)
    assert "{" in SYSTEM_PROMPT
    assert "}" in SYSTEM_PROMPT
