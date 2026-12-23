import json

import pytest

from meeting_notes.parsing import notes_json_schema


def test_notes_json_schema_type_and_properties():
    s = notes_json_schema()
    assert s["type"] == "object"
    assert {"summary", "decisions", "action_items", "open_questions"} <= set(s["properties"])


def test_notes_json_schema_contains_required_fields():
    text = json.dumps(notes_json_schema())
    for field in ("task", "owner", "deadline", "quote", "text"):
        assert f'"{field}"' in text, field


def test_notes_json_schema_is_deterministic():
    s1 = notes_json_schema()
    s2 = notes_json_schema()
    assert s1 == s2
