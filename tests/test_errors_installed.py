from meeting_notes.errors import friendly_error
from meeting_notes.ollama_client import ModelNotFound


def test_friendly_error_model_not_found_with_installed():
    exc = ModelNotFound("Run: ollama pull tiny")
    result = friendly_error(exc, installed=["gemma4:e4b", "qwen2.5:7b"])
    assert result.endswith("Installed models: gemma4:e4b, qwen2.5:7b.")


def test_friendly_error_model_not_found_without_installed():
    exc = ModelNotFound("Run: ollama pull tiny")
    result = friendly_error(exc)
    assert result == "Run: ollama pull tiny"


def test_friendly_error_other_exceptions_ignores_installed():
    from meeting_notes.ollama_client import OllamaUnavailable, OllamaTimeout
    from meeting_notes.pipeline import GenerationError
    
    exc = OllamaUnavailable("Ollama not running")
    result = friendly_error(exc, installed=["gemma4:e4b"])
    assert "Installed models" not in result

    exc = OllamaTimeout("Request timed out")
    result = friendly_error(exc, installed=["gemma4:e4b"])
    assert "Installed models" not in result

    exc = GenerationError("Generation failed")
    result = friendly_error(exc, installed=["gemma4:e4b"])
    assert "Installed models" not in result
