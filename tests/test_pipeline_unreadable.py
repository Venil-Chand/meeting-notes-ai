from meeting_notes.pipeline import generate_notes, GenerationError
from meeting_notes.fake_client import FakeOllamaClient


def test_generate_notes_raises_generation_error_on_invalid_json():
    """Test that a non-JSON answer raises GenerationError with the expected message."""
    client = FakeOllamaClient(responses=["this is not json"] * 5)
    try:
        generate_notes("Alex: hi", client, "fake-model")
    except GenerationError as e:
        assert "could not be read" in str(e)
    else:
        raise AssertionError("expected GenerationError")


def test_generate_notes_raises_generation_error_on_empty_string():
    """Test that an empty string answer raises GenerationError."""
    client = FakeOllamaClient(responses=[""] * 5)
    try:
        generate_notes("Alex: hi", client, "fake-model")
    except GenerationError as e:
        assert "could not be read" in str(e)
    else:
        raise AssertionError("expected GenerationError")


def test_generate_notes_raises_generation_error_on_malformed_json():
    """Test that malformed JSON raises GenerationError."""
    client = FakeOllamaClient(responses=["{invalid json}"] * 5)
    try:
        generate_notes("Alex: hi", client, "fake-model")
    except GenerationError as e:
        assert "could not be read" in str(e)
    else:
        raise AssertionError("expected GenerationError")
