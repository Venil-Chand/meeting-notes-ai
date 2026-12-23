import requests
from meeting_notes.ollama_client import OllamaClient, OllamaTimeout


class Slow:
    def post(self, url, **kw):
        raise requests.Timeout("slow")


def test_chat_json_timeout_message():
    client = OllamaClient(session=Slow(), timeout=42)
    try:
        client.chat_json("m", "s", "u")
    except OllamaTimeout as e:
        assert "42" in str(e) and "seconds" in str(e)
    else:
        raise AssertionError("expected OllamaTimeout")


def test_chat_json_timeout_message_default():
    client = OllamaClient(session=Slow())
    try:
        client.chat_json("m", "s", "u")
    except OllamaTimeout as e:
        assert "120" in str(e) and "seconds" in str(e)
    else:
        raise AssertionError("expected OllamaTimeout")


def test_chat_json_timeout_message_custom():
    client = OllamaClient(session=Slow(), timeout=999)
    try:
        client.chat_json("m", "s", "u")
    except OllamaTimeout as e:
        assert "999" in str(e) and "seconds" in str(e)
    else:
        raise AssertionError("expected OllamaTimeout")
