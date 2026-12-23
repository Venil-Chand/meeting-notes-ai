import pytest
from meeting_notes.errors import friendly_error
from meeting_notes.ollama_client import OllamaUnavailable, ModelNotFound, OllamaTimeout
from meeting_notes.pipeline import GenerationError


def test_friendly_error_ollama_unavailable():
    exc = OllamaUnavailable("down")
    text = friendly_error(exc)
    assert "Start Ollama" in text
    assert len(text.split()) >= 8
    assert text[0].isupper()


def test_friendly_error_ollama_timeout():
    exc = OllamaTimeout("slow")
    text = friendly_error(exc)
    assert "longer timeout" in text
    assert "smaller model" in text
    assert len(text.split()) >= 8
    assert text[0].isupper()


def test_friendly_error_model_not_found():
    exc = ModelNotFound("Model tiny is not installed. Run: ollama pull tiny")
    text = friendly_error(exc)
    assert "ollama pull tiny" in text
    assert len(text.split()) >= 8
    assert text[0].isupper()


def test_friendly_error_generation_error():
    exc = GenerationError("The answer was not valid.")
    text = friendly_error(exc)
    assert "Try again or choose another model." in text
    assert len(text.split()) >= 8
    assert text[0].isupper()
