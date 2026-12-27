from meeting_notes.errors import friendly_error
from meeting_notes.ollama_client import OllamaUnavailable, ModelNotFound, OllamaTimeout
from meeting_notes.pipeline import GenerationError


def test_ollama_unavailable_message():
    exc = OllamaUnavailable("down")
    text = friendly_error(exc)
    assert "Start Ollama" in text
    assert len(text.split()) >= 8


def test_ollama_timeout_longer_timeout():
    exc = OllamaTimeout("slow")
    text = friendly_error(exc)
    assert "longer timeout" in text
    assert "smaller model" in text
    assert len(text.split()) >= 8


def test_generation_error_with_try_again_preserved():
    told = "The answer could not be read. Try again or choose another model."
    exc = GenerationError(told)
    result = friendly_error(exc)
    assert result == told


def test_generation_error_without_try_again_appended():
    unclear = GenerationError("The answer could not be read.")
    text = friendly_error(unclear)
    assert "The answer could not be read." in text
    assert "Try again or choose another model." in text
    assert len(text.split()) >= 8
