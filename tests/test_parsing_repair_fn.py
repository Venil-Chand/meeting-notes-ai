
from meeting_notes.parsing import repair_json


def test_repair_json_trailing_comma():
    assert repair_json('{"a": [1, 2,], "b": 3,}') == '{"a": [1, 2], "b": 3}'


def test_repair_json_curly_quotes():
    assert repair_json('{“summary”: “ok”}') == '{"summary": "ok"}'


def test_repair_json_combined():
    text = '{“a”: [1, 2,], “b”: 3,}'
    expected = '{"a": [1, 2], "b": 3}'
    assert repair_json(text) == expected
