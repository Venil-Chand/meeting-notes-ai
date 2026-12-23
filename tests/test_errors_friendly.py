import pytest
from meeting_notes.errors import friendly_error
from meeting_notes.ollama_client import OllamaUnavailable, ModelNotFound, OllamaTimeout
from meeting_notes.pipeline import GenerationError


def test_friendly_error_ollama_unavailable():
    assert "Start Ollama" in friendly_error(OllamaUnavailable("down"))


def test_friendly_error_model_not_found():
    assert "ollama pull tiny" in friendly_error(ModelNotFound("Run: ollama pull tiny"))


def test_friendly_error_ollama_timeout_and_generation_error():
    m = friendly_error(OllamaTimeout("slow"))
    assert "longer timeout" in m and "smaller model" in m
    assert "Try again" in friendly_error(GenerationError("bad json")) and friendly_error(RuntimeError("boom")).startswith("Something went wrong")
