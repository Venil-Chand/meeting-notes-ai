import json
from meeting_notes.fake_client import FakeOllamaClient, FAKE_NOTES_JSON


def test_fake_notes_json_structure():
    data = json.loads(FAKE_NOTES_JSON)
    assert data["action_items"][0]["owner"] == "Priya"
    assert data["action_items"][0]["deadline"] == "Friday"
    assert data["decisions"] == []


def test_fake_client_default_behavior():
    f = FakeOllamaClient()
    assert f.list_models() == ["fake-model"]
    assert f.chat_json("fake-model", "s", "u") == FAKE_NOTES_JSON


def test_fake_client_queue_responses():
    seq = FakeOllamaClient(responses=["a", "b"])
    assert [seq.chat_json("m", "s", "u"), seq.chat_json("m", "s", "u")] == ["a", "b"]
    assert seq.calls == [("m", "s", "u"), ("m", "s", "u")]


def test_fake_client_broken_mode():
    assert FakeOllamaClient(broken=True).chat_json("m", "s", "u") == "this is not json"


def test_fake_client_schema_parameter():
    assert FakeOllamaClient().chat_json("m", "s", "u", schema={"type": "object"}) == FAKE_NOTES_JSON
