from meeting_notes.ollama_client import OllamaClient, DEFAULT_URL


def test_default_url():
    assert DEFAULT_URL == "http://127.0.0.1:11434"


def test_constructor_with_trailing_slash_and_fake_session():
    c = OllamaClient("http://localhost:11434/", timeout=7, session="fake")
    assert (c.base_url, c.timeout, c.session) == ("http://localhost:11434", 7, "fake")


def test_constructor_with_defaults():
    d = OllamaClient()
    assert d.base_url == DEFAULT_URL and d.timeout == 120 and d.session is not None
