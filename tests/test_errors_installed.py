from meeting_notes.errors import friendly_error
from meeting_notes.ollama_client import ModelNotFound


def test_model_not_found_with_installed_models():
    exc = ModelNotFound("Run: ollama pull tiny")
    result = friendly_error(exc, installed=["gemma4:e4b", "qwen2.5:7b"])
    assert result.endswith("Installed models: gemma4:e4b, qwen2.5:7b.")


def test_model_not_found_with_single_installed_model():
    exc = ModelNotFound("Model tiny is not installed. Run: ollama pull tiny")
    result = friendly_error(exc, installed=["gemma4:e4b"])
    assert result == "Model tiny is not installed. Run: ollama pull tiny. Installed models: gemma4:e4b."


def test_model_not_found_without_installed_models():
    exc = ModelNotFound("Run: ollama pull tiny")
    result = friendly_error(exc, installed=None)
    assert result == "Run: ollama pull tiny"
