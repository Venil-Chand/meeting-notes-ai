import json
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_generate_notes_removes_unsupported_decision_and_warns():
    """Test that unsupported decisions are removed and warnings are added."""
    t = "Alex: We agreed to launch on Tuesday.\nPriya: Sounds good."
    answer = json.dumps({"summary": "Launch.", "decisions": [{"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."},
                                                             {"text": "Double the budget", "quote": "We agreed to double the budget."}]})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [d.text for d in n.decisions] == ["Launch on Tuesday"] and any("Double the budget" in w for w in n.warnings)


def test_generate_notes_keeps_action_items_without_quotes():
    """Test that action items without quotes get a warning but are kept."""
    t = "Alex: We agreed to launch on Tuesday.\nPriya: Sounds good."
    answer = json.dumps({"summary": "Launch.", "decisions": [{"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."}],
                         "action_items": [{"task": "Review the budget", "owner": "Priya", "deadline": "Friday"}]})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert len(n.action_items) == 1 and any("Review the budget" in w for w in n.warnings)


def test_generate_notes_keeps_supported_decisions():
    """Test that supported decisions are kept."""
    t = "Alex: We agreed to launch on Tuesday.\nPriya: Sounds good."
    answer = json.dumps({"summary": "Launch.", "decisions": [{"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."}]})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [d.text for d in n.decisions] == ["Launch on Tuesday"] and len(n.warnings) == 0
