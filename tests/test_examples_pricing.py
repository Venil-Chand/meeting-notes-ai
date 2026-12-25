from meeting_notes.examples import EXAMPLE_RESULTS, example_result
from meeting_notes.samples import SAMPLES


def test_example_results_structure():
    assert "Pricing check-in" in EXAMPLE_RESULTS
    r = EXAMPLE_RESULTS["Pricing check-in"]
    assert set(r) == {"summary", "decisions", "action_items", "open_questions"}
    assert isinstance(r["summary"], str) and len(r["summary"]) > 0


def test_example_result_returns_copy():
    original_action_items = example_result("Pricing check-in")["action_items"]
    modified_action_items = example_result("Pricing check-in")["action_items"]
    assert original_action_items is not modified_action_items
    original_action_items.clear()
    assert len(example_result("Pricing check-in")["action_items"]) > 0


def test_example_result_quotes_in_transcript():
    r = example_result("Pricing check-in")
    quotes = [x["quote"] for x in r["decisions"] + r["action_items"] + r["open_questions"]]
    assert all(q and q in SAMPLES["Pricing check-in"] for q in quotes)


def test_example_result_decisions_empty():
    r = example_result("Pricing check-in")
    assert r["decisions"] == []
