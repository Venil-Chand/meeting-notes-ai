def test_t0207_05():
    from meeting_notes.errors import friendly_error
    from meeting_notes.ollama_client import OllamaError
    m = friendly_error(OllamaError("model requires more system memory (8.0 GiB) than is available (4.1 GiB)"))
    assert "smaller model" in m and "memory" in m
