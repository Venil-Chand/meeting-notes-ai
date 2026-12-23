from meeting_notes.pipeline import generate_notes, GenerationError
from meeting_notes.fake_client import FakeOllamaClient, FAKE_NOTES_JSON


def test_generate_notes_retry_on_invalid_json():
    c = FakeOllamaClient(responses=["not json", FAKE_NOTES_JSON])
    n = generate_notes("Priya: I'll check the pricing page by Friday.", c, "fake-model")
    assert len(c.calls) == 2 and "Reply with JSON only." in c.calls[1][2] and n.action_items[0].owner == "Priya"


def test_generate_notes_raises_on_double_failure():
    try:
        generate_notes("Alex: hi", FakeOllamaClient(responses=["bad", "still bad"]), "fake-model")
    except GenerationError:
        pass
    else:
        raise AssertionError("expected GenerationError")
