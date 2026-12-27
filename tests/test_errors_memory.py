from meeting_notes.errors import friendly_error
from meeting_notes.ollama_client import OllamaError


def test_friendly_error_memory():
    exc = OllamaError("model requires more system memory (8.0 GiB) than is available (4.1 GiB)")
    m = friendly_error(exc)
    assert "smaller model" in m and "memory" in m


def test_friendly_error_memory_case_insensitive():
    exc = OllamaError("MODEL REQUIRES MORE SYSTEM MEMORY THAN IS AVAILABLE")
    m = friendly_error(exc)
    assert "smaller model" in m and "memory" in m


def test_friendly_error_other_exception_unchanged():
    exc = ValueError("some other error")
    m = friendly_error(exc)
    assert "Something went wrong" in m
