from meeting_notes.pipeline import generate_notes, GenerationError
from meeting_notes.fake_client import FakeOllamaClient


def test_generate_notes_raises_generation_error_on_invalid_json():
    """Test that a non-JSON response raises GenerationError."""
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


def test_generate_notes_raises_generation_error_on_partial_json():
    """Test that a partial JSON response raises GenerationError."""
    client = FakeOllamaClient(responses=["{invalid json"])
    try:
        generate_notes("Alex: hi", client, "fake-model")
        assert False, "expected GenerationError"
    except GenerationError as e:
        assert "could not be read" in str(e)


def test_generate_notes_raises_generation_error_on_null_response():
    """Test that a null response raises GenerationError."""
    client = FakeOllamaClient(responses=["null"])
    try:
        generate_notes("Alex: hi", client, "fake-model")
        assert False, "expected GenerationError"
    except GenerationError as e:
        assert "could not be read" in str(e)
