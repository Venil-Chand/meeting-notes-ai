def test_t0210_11():
    from meeting_notes.parsing import answer_schema, parse_notes
    from meeting_notes.pipeline import generate_notes
    from meeting_notes.fake_client import FakeOllamaClient, FAKE_NOTES_JSON
    s = answer_schema()
    assert set(s["properties"]) == set(s["required"]) == {"summary", "decisions", "action_items", "open_questions"}, (sorted(s["properties"]), s.get("required"))
    for name, fields in {"ActionItem": {"task", "owner", "deadline", "quote"}, "Decision": {"text", "quote"}, "OpenQuestion": {"text", "quote"}}.items():
        part = s["$defs"][name]
        assert set(part["properties"]) == set(part["required"]) == fields, (name, sorted(part["properties"]), part.get("required"))
    schemas = []
    class Recording(FakeOllamaClient):
        def chat_json(self, model, system, user, schema=None):
            schemas.append(schema)
            return "not json" if len(schemas) == 1 else FAKE_NOTES_JSON
    generate_notes("Priya: I'll check the pricing page by Friday.", Recording(), "fake-model")
    assert len(schemas) == 2 and schemas[0] == s and schemas[1] == s, "both the first request and the retry must send answer_schema()"
    n = parse_notes('{"summary": "S", "action_items": [{"task": "Book a room", "id": "1"}, {"task": "Send the slides", "id": "1"}], "warnings": ["made up"], "not_decided": [{"text": "x"}]}')
    ids = [a.id for a in n.action_items]
    assert len(set(ids)) == 2 and "1" not in ids, ids
    assert n.warnings == [] and n.not_decided == [], (n.warnings, n.not_decided)
    try:
        parse_notes('{"summary": "S", "action_items": ["Book a room"]}')
    except ValueError:
        pass  # an entry that is plain text and no dict is reported as before; it must not end in an AttributeError
