from meeting_notes import parsing
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient, FAKE_NOTES_JSON


def test_answer_schema_structure():
    s = parsing.answer_schema()
    assert {"summary", "decisions", "action_items", "open_questions"} <= set(s["properties"]), sorted(s["properties"])
    for name, part in {"the whole answer": s, **s["$defs"]}.items():
        assert set(part.get("required", [])) == set(part["properties"]), f"{name}: every field must be required, also the quote: {part.get('required')}"


def test_answer_schema_excludes_internal_fields():
    class Later(parsing.MeetingNotes):
        warnings: list[str] = []
        not_decided: list[str] = []
    real, parsing.MeetingNotes = parsing.MeetingNotes, Later
    try:
        later = parsing.answer_schema()
    finally:
        parsing.MeetingNotes = real
    assert not {"warnings", "not_decided"} & set(later["properties"]), "the app fills warnings and not_decided itself; the model must not see them"


def test_generate_notes_sends_schema():
    class Recording(FakeOllamaClient):
        def chat_json(self, model, system, user, schema=None):
            self.schema = schema
            return FAKE_NOTES_JSON
    
    c = Recording()
    generate_notes("Priya: I'll check the pricing page by Friday.", c, "fake-model")
    assert c.schema == parsing.answer_schema(), "generate_notes must send answer_schema() with the request"
