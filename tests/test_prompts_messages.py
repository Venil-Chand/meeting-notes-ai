import pytest
from meeting_notes.prompts import SYSTEM_PROMPT, build_messages


def test_build_messages_wraps_transcript():
    """Test that the transcript is wrapped correctly."""
    system, user = build_messages("Alex: hello")
    assert system == SYSTEM_PROMPT
    assert user.count("<transcript>") == 1
    assert "Alex: hello" in user
    assert user.rstrip().endswith("</transcript>")


def test_build_messages_empty_transcript():
    """Test that empty transcript is handled correctly."""
    system, user = build_messages("")
    assert system == SYSTEM_PROMPT
    assert "<transcript>" in user
    assert "</transcript>" in user


def test_build_messages_multiline_transcript():
    """Test that multiline transcript is preserved."""
    transcript = "Speaker A: Hello\nSpeaker B: Hi there"
    system, user = build_messages(transcript)
    assert system == SYSTEM_PROMPT
    assert "Speaker A: Hello" in user
    assert "Speaker B: Hi there" in user
