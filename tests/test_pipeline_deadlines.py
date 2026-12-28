def test_t0129_08():
    import json
    from meeting_notes.pipeline import generate_notes
    from meeting_notes.fake_client import FakeOllamaClient
    t = "Priya: I'll check the pricing page by Friday."
    answer = json.dumps({"summary": "s", "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "by friday",
                                                          "quote": "I'll check the pricing page by Friday."}]})
    assert generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model").action_items[0].deadline == "Friday"
