import json
from meeting_notes.parsing import notes_json_schema


def test_notes_json_schema_type():
    s = notes_json_schema()
    assert s["type"] == "object"


def test_notes_json_schema_properties():
    s = notes_json_schema()
    assert {"summary", "decisions", "action_items", "open_questions"} <= set(s["properties"])


def test_notes_json_schema_contains_required_fields():
    s = notes_json_schema()
    text = json.dumps(s)
    for field in ("task", "owner", "deadline", "quote", "text"):
        assert f'"{field}"' in text, field
