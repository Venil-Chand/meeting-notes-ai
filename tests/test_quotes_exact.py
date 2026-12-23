import json
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_t0130_09():
    t = "Alex: We agreed to launch the new website on Tuesday.\nPriya: I will check the pricing page by Friday."
    answer = json.dumps({"summary": "Launch.", "decisions": [{"text": "Launch the new website on Tuesday", "quote": "We agreed to launch the new web site on Tuesday"}],
                         "action_items": [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."}]})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [d.quote for d in n.decisions] == ["We agreed to launch the new website on Tuesday."]
    assert [a.quote for a in n.action_items] == ["I will check the pricing page by Friday."]
    assert n.warnings == []
