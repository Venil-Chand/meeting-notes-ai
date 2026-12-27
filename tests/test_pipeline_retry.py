import pytest
from meeting_notes.pipeline import generate_notes, GenerationError
from meeting_notes.fake_client import FakeOllamaClient, FAKE_NOTES_JSON


def test_short_transcript_with_one_bad_answer():
    """Test that a short transcript retries once when the first answer is invalid JSON."""
    c = FakeOllamaClient(responses=["not json", FAKE_NOTES_JSON])
    n = generate_notes("Priya: I'll check the pricing page by Friday.", c, "fake-model")
    assert len(c.calls) == 2
    assert "Reply with JSON only." in c.calls[1][2]
    assert n.action_items[0].owner == "Priya"


def test_long_transcript_with_one_bad_answer():
    """Test that a long transcript also retries once when the first answer is invalid JSON."""
    long_text = "Speaker A: Hello.\nSpeaker B: Hi.\n" * 100
    c = FakeOllamaClient(responses=["not json", FAKE_NOTES_JSON])
    n = generate_notes(long_text, c, "fake-model")
    assert len(c.calls) == 2
    assert "Reply with JSON only." in c.calls[1][2]


def test_both_answers_fail_raises_generation_error():
    """Test that if both answers are invalid, GenerationError is raised."""
    c = FakeOllamaClient(responses=["bad", "still bad"])
    with pytest.raises(GenerationError):
        generate_notes("Alex: hi", c, "fake-model")


def test_long_transcript_with_both_answers_fail_raises_generation_error():
    """Test that a long transcript also raises GenerationError if both answers fail."""
    long_text = "Speaker A: Hello.\nSpeaker B: Hi.\n" * 100
    c = FakeOllamaClient(responses=["bad", "still bad"])
    with pytest.raises(GenerationError):
        generate_notes(long_text, c, "fake-model")
