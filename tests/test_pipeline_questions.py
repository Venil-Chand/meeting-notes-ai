def test_t0131_08():
    import json
    from meeting_notes.pipeline import generate_notes
    from meeting_notes.fake_client import FakeOllamaClient
    from meeting_notes.samples import SAMPLES
    answer = json.dumps({"summary": "Pricing.", "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday",
                         "quote": "I'll check the pricing page by Friday."}], "decisions": [], "open_questions": []})
    n = generate_notes(SAMPLES["Pricing check-in"], FakeOllamaClient(responses=[answer]), "fake-model")
    assert any("redesign" in q.text.lower() for q in n.open_questions)
    assert n.decisions == [] and [(a.owner, a.deadline) for a in n.action_items] == [("Priya", "Friday")]
