
from meeting_notes.parsing import parse_notes


def test_parse_from_json_string():
    raw = 'Here are the notes:\n```json\n{"summary": "Pricing.", "decisions": [], "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I\'ll check the pricing page by Friday."}], "open_questions": []}\n```'
    n = parse_notes(raw)
    assert n.action_items[0].owner == "Priya" and n.summary == "Pricing."


def test_parse_from_dict():
    n = parse_notes({"summary": "x"})
    assert n.summary == "x"


def test_parse_invalid_json_raises():
    for bad in ("no json here", '{"action_items": [{"task": ""}]}', "[1, 2]"):
        try:
            parse_notes(bad)
        except ValueError as e:
            assert "meeting notes" in str(e).lower(), str(e)
        else:
            raise AssertionError(bad)
