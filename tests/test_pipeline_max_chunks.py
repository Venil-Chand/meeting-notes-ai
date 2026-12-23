from meeting_notes.pipeline import generate_notes, GenerationError, MAX_CHUNKS
from meeting_notes.fake_client import FakeOllamaClient


def test_max_chunks_constant():
    assert MAX_CHUNKS == 20


def test_long_transcript_raises_error():
    c = FakeOllamaClient()
    try:
        generate_notes("Alex: We talk.\n" * 12000, c, "fake-model")
    except GenerationError as e:
        assert "too long" in str(e)
    else:
        raise AssertionError("expected GenerationError")


def test_long_transcript_no_calls():
    c = FakeOllamaClient()
    try:
        generate_notes("Alex: We talk.\n" * 12000, c, "fake-model")
    except GenerationError:
        pass
    else:
        raise AssertionError("expected GenerationError")
    
    assert c.calls == []
