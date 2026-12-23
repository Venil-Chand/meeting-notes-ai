from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_generate_notes_passes_participants_to_build_messages():
    """Test that participants are passed to build_messages in the chunked path."""
    c = FakeOllamaClient()
    transcript = "Alex: We talk.\n" * 1200 + "Priya: I'll check the pricing page by Friday."
    generate_notes(transcript, c, "fake-model")
    
    assert len(c.calls) > 1
    for _, _, user in c.calls:
        assert "Participants: Alex, Priya" in user


def test_generate_notes_single_chunk_passes_participants():
    """Test that participants are passed even for short transcripts."""
    c = FakeOllamaClient()
    transcript = "Alex: Hello.\nPriya: Hi."
    generate_notes(transcript, c, "fake-model")
    
    assert len(c.calls) == 1
    _, _, user = c.calls[0]
    assert "Participants: Alex, Priya" in user


def test_generate_notes_participants_order():
    """Test that participants are ordered by first appearance."""
    c = FakeOllamaClient()
    transcript = "Bob: First.\nAlice: Second.\nBob: Third."
    generate_notes(transcript, c, "fake-model")
    
    assert len(c.calls) == 1
    _, _, user = c.calls[0]
    assert "Participants: Bob, Alice" in user
