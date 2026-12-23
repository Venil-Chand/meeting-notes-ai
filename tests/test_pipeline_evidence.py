import json
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_generate_notes_removes_unsupported_decision():
    """Test that unsupported decisions are removed and warnings added."""
    t = "Alex: We agreed to launch on Tuesday.\nPriya: Sounds good."
    answer = json.dumps({"summary": "Launch.", "decisions": [{"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."},
                                                             {"text": "Double the budget", "quote": "We agreed to double the budget."}]})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [d.text for d in n.decisions] == ["Launch on Tuesday"] and any("Double the budget" in w for w in n.warnings)


def test_generate_notes_keeps_supported_decision():
    """Test that supported decisions are kept."""
    t = "Alex: We agreed to launch on Tuesday.\nPriya: Sounds good."
    answer = json.dumps({"summary": "Launch.", "decisions": [{"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."}]})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert [d.text for d in n.decisions] == ["Launch on Tuesday"] and len(n.warnings) == 0


def test_generate_notes_handles_missing_quotes_in_action_items():
    """Test that action items with missing quotes get warnings."""
    t = "Alex: We agreed to launch on Tuesday.\nPriya: Sounds good."
    answer = json.dumps({"summary": "Launch.", "decisions": [{"text": "Launch on Tuesday", "quote": "We agreed to launch on Tuesday."}],
                         "action_items": [{"task": "Review budget", "owner": "Priya"}]})
    n = generate_notes(t, FakeOllamaClient(responses=[answer]), "fake-model")
    assert any("Review budget" in w for w in n.warnings)
