from meeting_notes.pipeline import generate_notes, GenerationError
from meeting_notes.fake_client import FakeOllamaClient


def test_generate_notes_raises_generation_error_on_invalid_json():
    """Test that a non-JSON response raises GenerationError with expected message."""
    client = FakeOllamaClient(responses=["this is not json"])
    try:
        generate_notes("Alex: hi", client, "fake-model")
        assert False, "expected GenerationError"
    except GenerationError as e:
        assert "could not be read" in str(e)


def test_generate_notes_raises_generation_error_on_empty_string():
    """Test that an empty string response raises GenerationError."""
    client = FakeOllamaClient(responses=[""])
    try:
        generate_notes("Alex: hi", client, "fake-model")
        assert False, "expected GenerationError"
    except GenerationError as e:
        assert "could not be read" in str(e)


def test_generate_notes_raises_generation_error_on_random_text():
    """Test that random text response raises GenerationError."""
    client = FakeOllamaClient(responses=["random garbage text here"])
    try:
        generate_notes("Alex: hi", client, "fake-model")
        assert False, "expected GenerationError"
    except GenerationError as e:
        assert "could not be read" in str(e)
