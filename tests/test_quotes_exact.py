def test_t0130_09():
    import json
    from meeting_notes.pipeline import generate_notes
    from meeting_notes.fake_client import FakeOllamaClient
    t = "Alex: We agreed to launch the new website on Tuesday.\nPriya: I will check the pricing page by Friday.\nAlex: Who will tell the customers about it?"
    answer = json.dumps({"summary": "Launch.", "decisions": [{"text": "Launch the new website on Tuesday", "quote": "We agreed to launch the new web site on Tuesday"}],
                         "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}],
                         "open_questions": [{"text": "Who tells the customers?", "quote": "Who will tell the costumers about it?"}]})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [d.quote for d in n.decisions] == ["We agreed to launch the new website on Tuesday."], (n.decisions, n.warnings)
    assert [a.quote for a in n.action_items] == ["I will check the pricing page by Friday."], n.action_items
    assert [q.quote for q in n.open_questions] == ["Who will tell the customers about it?"], n.open_questions
    assert n.warnings == [], n.warnings
