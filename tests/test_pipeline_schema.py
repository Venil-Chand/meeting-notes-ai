from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient, FAKE_NOTES_JSON


class Recording(FakeOllamaClient):
    def chat_json(self, model, system, user, schema=None):
        self.schema = schema
        return FAKE_NOTES_JSON


def test_generate_notes_passes_schema():
    c = Recording()
    generate_notes("Priya: I'll check the pricing page by Friday.", c, "fake-model")
    assert c.schema["type"] == "object" and "action_items" in c.schema["properties"]
