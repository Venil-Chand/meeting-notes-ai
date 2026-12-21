import pytest
from meeting_notes.prompts import build_messages, SYSTEM_PROMPT


def test_build_messages_wraps_transcript():
    """Test that the transcript is wrapped correctly."""
    transcript = "Alex: hello"
    system, user = build_messages(transcript)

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
    """Test that multiline transcripts are preserved."""
    transcript = "Speaker A: First line\nSpeaker B: Second line"
    system, user = build_messages(transcript)

    assert system == SYSTEM_PROMPT
    assert "Speaker A: First line" in user
    assert "Speaker B: Second line" in user


def test_build_messages_returns_tuple():
    """Test that build_messages returns a tuple of two strings."""
    transcript = "Test transcript"
    result = build_messages(transcript)

    assert isinstance(result, tuple)
    assert len(result) == 2
    assert isinstance(result[0], str)
    assert isinstance(result[1], str)
