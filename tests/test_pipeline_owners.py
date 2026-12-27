def test_t0128_07():
    import json
    from meeting_notes.pipeline import generate_notes
    from meeting_notes.fake_client import FakeOllamaClient
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Check the pricing page", "owner": "I", "deadline": "Friday",
                                                          "quote": "I'll check the pricing page by Friday."}]})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [a.owner for a in n.action_items][0] == "Priya"
