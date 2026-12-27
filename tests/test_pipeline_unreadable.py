import pytest

from meeting_notes.pipeline import generate_notes, GenerationError
from meeting_notes.fake_client import FakeOllamaClient


def test_generate_notes_raises_generation_error_on_bad_json():
    """Test that a bad JSON response raises GenerationError."""
    client = FakeOllamaClient(responses=["this is not json"] * 5)
    with pytest.raises(GenerationError) as exc_info:
        generate_notes("Alex: hi", client, "fake-model")
    assert "could not be read" in str(exc_info.value)


def test_generate_notes_raises_generation_error_with_chain():
    """Test that the exception chain is preserved."""
    client = FakeOllamaClient(responses=["bad"] * 5)
    with pytest.raises(GenerationError) as exc_info:
        generate_notes("Alex: hi", client, "fake-model")
    assert isinstance(exc_info.value.__cause__, ValueError)


def test_generate_notes_raises_generation_error_message():
    """Test that the error message is exactly as expected."""
    client = FakeOllamaClient(responses=["bad"] * 5)
    with pytest.raises(GenerationError) as exc_info:
        generate_notes("Alex: hi", client, "fake-model")
    assert str(exc_info.value) == "The model's answer could not be read as meeting notes. Try again or choose another model."
