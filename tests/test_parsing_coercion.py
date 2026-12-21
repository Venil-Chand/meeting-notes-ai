from meeting_notes.parsing import parse_notes


def test_parse_string_decisions_and_questions():
    raw = '{"decisions": ["Ship v2 on Monday"], "open_questions": ["Who owns QA?"], "action_items": [{"task": "Write tests", "owner": null, "deadline": null, "quote": null}]}'
    n = parse_notes(raw)
    assert n.summary == ""
    assert n.decisions[0].text == "Ship v2 on Monday"
    assert n.decisions[0].quote == ""
    assert n.open_questions[0].text == "Who owns QA?"
    assert (n.action_items[0].owner, n.action_items[0].deadline) == ("Unassigned", "Not specified")


def test_parse_null_lists_become_empty():
    raw = '{"action_items": null, "decisions": null}'
    n = parse_notes(raw)
    assert n.action_items == []
    assert n.decisions == []
    assert n.open_questions == []


def test_parse_mixed_list_with_string_and_dict():
    raw = '{"decisions": ["First decision", {"text": "Second decision"}], "open_questions": [], "action_items": []}'
    n = parse_notes(raw)
    assert n.decisions[0].text == "First decision"
    assert n.decisions[1].text == "Second decision"


def test_parse_empty_string_decisions():
    raw = '{"decisions": "", "open_questions": [], "action_items": []}'
    n = parse_notes(raw)
    # Empty string becomes empty list after coercion logic (handled by model_validate default)
    assert n.decisions == []
