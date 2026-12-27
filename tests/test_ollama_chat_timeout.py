import requests
from meeting_notes.ollama_client import OllamaClient, OllamaTimeout


class Slow:
    def post(self, url, **kw):
        raise requests.Timeout("slow")


def test_chat_json_timeout():
    client = OllamaClient(session=Slow(), timeout=42)
    try:
        client.chat_json("m", "s", "u")
    except OllamaTimeout as e:
        assert "42" in str(e) and "seconds" in str(e)
    else:
        raise AssertionError("expected OllamaTimeout")


def test_chat_json_timeout_default():
    client = OllamaClient(session=Slow())
    try:
        client.chat_json("m", "s", "u")
    except OllamaTimeout as e:
        assert "120" in str(e) and "seconds" in str(e)
    else:
        raise AssertionError("expected OllamaTimeout")


def test_chat_json_timeout_message_format():
    client = OllamaClient(session=Slow(), timeout=99)
    try:
        client.chat_json("m", "s", "u")
    except OllamaTimeout as e:
        msg = str(e)
        assert "No answer after" in msg
        assert "seconds" in msg
        assert "Try a longer timeout or a smaller model" in msg
    else:
        raise AssertionError("expected OllamaTimeout")
