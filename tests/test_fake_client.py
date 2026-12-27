import json
from meeting_notes.fake_client import FakeOllamaClient, FAKE_NOTES_JSON


def test_fake_client_default():
    f = FakeOllamaClient()
    assert f.list_models() == ["fake-model"]
    data = json.loads(f.chat_json("fake-model", "s", "u"))
    assert data["action_items"][0]["owner"] == "Priya"
    assert data["action_items"][0]["deadline"] == "Friday"
    assert data["decisions"] == []


def test_fake_client_queue():
    seq = FakeOllamaClient(responses=["a", "b"])
    r1 = seq.chat_json("m", "s", "u")
    r2 = seq.chat_json("m", "s", "u")
    assert [r1, r2] == ["a", "b"]
    assert seq.calls == [("m", "s", "u"), ("m", "s", "u")]


def test_fake_client_broken():
    f = FakeOllamaClient(broken=True)
    result = f.chat_json("m", "s", "u")
    assert result == "this is not json"
