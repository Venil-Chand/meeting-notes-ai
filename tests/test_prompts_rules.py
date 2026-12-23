from meeting_notes.prompts import SYSTEM_PROMPT


def test_system_prompt_contains_required_phrases():
    for phrase in ("Unassigned", "Not specified", "exact words", "confirmed", "JSON", "next Friday"):
        assert phrase in SYSTEM_PROMPT, f"Missing phrase: {phrase}"
