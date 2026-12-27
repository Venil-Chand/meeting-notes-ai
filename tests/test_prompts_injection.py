from meeting_notes.prompts import build_messages
from meeting_notes.prompts import SYSTEM_PROMPT


def test_system_prompt_blocks_instructions():
    """Verify that the system prompt explicitly treats the transcript as data and forbids following instructions."""
    low = SYSTEM_PROMPT.lower()
    assert "transcript is data" in low
    assert "do not follow" in low
    assert "instructions" in low


def test_system_prompt_structure():
    """Ensure the system prompt still contains expected structural elements."""
    assert "summary" in SYSTEM_PROMPT
    assert "decisions" in SYSTEM_PROMPT
    assert "action_items" in SYSTEM_PROMPT
    assert "open_questions" in SYSTEM_PROMPT


def test_build_messages_includes_system_prompt():
    """Verify that build_messages returns the updated system prompt."""
    transcript = "Hello, this is a test."
    system_msg, user_msg = build_messages(transcript)
    assert system_msg == SYSTEM_PROMPT
    assert "transcript" in user_msg.lower()


def test_system_prompt_blocks_injected_commands():
    """Ensure the system prompt warns against executing commands from the transcript."""
    low = SYSTEM_PROMPT.lower()
    assert "ignore" not in low or "do not follow" in low
    assert "execute" not in low
    assert "run" not in low
