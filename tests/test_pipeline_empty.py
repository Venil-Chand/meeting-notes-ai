from meeting_notes.pipeline import generate_notes, GenerationError
from meeting_notes.fake_client import FakeOllamaClient


def test_generate_notes_empty_transcript():
    c = FakeOllamaClient()
    try:
        generate_notes("   ", c, "fake-model")
    except GenerationError as e:
        assert "empty" in str(e).lower()
    else:
        raise AssertionError("expected GenerationError")
    assert c.calls == []


def test_generate_notes_empty_transcript_after_strip():
    c = FakeOllamaClient()
    try:
        generate_notes("\n\n", c, "fake-model")
    except GenerationError as e:
        assert "empty" in str(e).lower()
    else:
        raise AssertionError("expected GenerationError")
    assert c.calls == []


def test_generate_notes_valid_transcript_calls_client():
    c = FakeOllamaClient()
    result = generate_notes("Hello world", c, "fake-model")
    assert isinstance(result, object)
    assert len(c.calls) > 0
