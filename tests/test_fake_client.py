import json
from meeting_notes.fake_client import FakeOllamaClient, FAKE_NOTES_JSON


def test_fake_notes_json_structure():
    data = json.loads(FAKE_NOTES_JSON)
    assert data["action_items"][0]["owner"] == "Priya"
    assert data["action_items"][0]["deadline"] == "Friday"
    assert data["decisions"] == []


def test_fake_client_default_responses():
    f = FakeOllamaClient()
    assert f.list_models() == ["fake-model"]
    assert f.chat_json("fake-model", "s", "u") == FAKE_NOTES_JSON


def test_fake_client_queued_responses():
    seq = FakeOllamaClient(responses=["a", "b"])
    result1 = seq.chat_json("m", "s", "u")
    result2 = seq.chat_json("m", "s", "u")
    assert [result1, result2] == ["a", "b"]
    assert seq.calls == [("m", "s", "u"), ("m", "s", "u")]


def test_fake_client_broken_mode():
    client = FakeOllamaClient(broken=True)
    assert client.chat_json("m", "s", "u") == "this is not json"


def test_fake_client_schema_parameter():
    client = FakeOllamaClient()
    schema = {"type": "object"}
    result = client.chat_json("m", "s", "u", schema=schema)
    assert result == FAKE_NOTES_JSON
