def test_t0127_08():
    import json
    from meeting_notes.pipeline import generate_notes
    from meeting_notes.fake_client import FakeOllamaClient
    t = "Priya: I'll check the pricing page by Friday.\nSam: I will send the slides to Ben."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday",
                                                          "quote": "I'll check the pricing page by Friday."}]})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [(a.owner, a.task) for a in n.action_items] == [("Priya", "Check the pricing page"), ("Sam", "Send the slides to Ben")]
