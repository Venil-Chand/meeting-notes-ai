def test_t0207_02():
    from meeting_notes.parsing import parse_notes
    n = parse_notes('{"summary": "Pricing.", "action_items": [{"task": "Check the pricing page", "owner": "Priya",},],}')
    assert n.summary == "Pricing." and n.action_items[0].owner == "Priya"
