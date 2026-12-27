from meeting_notes.prompts import build_messages, SYSTEM_PROMPT


def test_build_messages_wraps_transcript():
    """Test that the transcript is wrapped correctly in the user message."""
    transcript = "Alex: hello"
    system, user = build_messages(transcript)

    assert system == SYSTEM_PROMPT
    assert user.count("<transcript>") == 1
    assert "Alex: hello" in user
    assert user.rstrip().endswith("</transcript>")


def test_build_messages_empty_transcript():
    """Test that an empty transcript is still wrapped correctly."""
    system, user = build_messages("")

    assert system == SYSTEM_PROMPT
    assert "<transcript>" in user
    assert "</transcript>" in user
    assert user.rstrip().endswith("</transcript>")


def test_build_messages_multiline_transcript():
    """Test that multiline transcripts are preserved."""
    transcript = "Line 1\nLine 2\nLine 3"
    system, user = build_messages(transcript)

    assert system == SYSTEM_PROMPT
    assert "Line 1" in user
    assert "Line 2" in user
    assert "Line 3" in user
    assert user.rstrip().endswith("</transcript>")
