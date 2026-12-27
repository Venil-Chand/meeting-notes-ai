import pytest

from meeting_notes.parsing import parse_notes


def test_parse_null_lists():
    n = parse_notes('{"decisions": null, "open_questions": null, "action_items": null}')
    assert n.decisions == []
    assert n.open_questions == []
    assert n.action_items == []


def test_parse_single_text_as_list_entry():
    raw = '{"decisions": "Ship v2 on Monday", "open_questions": {"text": "Who owns QA?"}, "action_items": {"task": "Write tests"}}'
    n = parse_notes(raw)
    assert len(n.decisions) == 1 and n.decisions[0].text == "Ship v2 on Monday"
    assert len(n.open_questions) == 1 and n.open_questions[0].text == "Who owns QA?"
    assert len(n.action_items) == 1 and n.action_items[0].task == "Write tests"


def test_parse_invalid_types_raise_value_error():
    for odd in (3.5, True, [[1]], {"x": 1}):
        for key in ("decisions", "open_questions", "action_items"):
            with pytest.raises(ValueError) as exc_info:
                parse_notes({key: odd})
            assert "meeting notes" in str(exc_info.value).lower()
