from meeting_notes.examples import EXAMPLE_RESULTS, example_result
from meeting_notes.samples import SAMPLES


def test_example_result_returns_copy():
    r1 = example_result("Pricing check-in")
    r2 = example_result("Pricing check-in")
    r1["action_items"].clear()
    assert len(r2["action_items"]) == 1, "example_result must return a copy"


def test_example_result_content_matches_sample():
    r = example_result("Pricing check-in")
    quotes = [x["quote"] for x in r["decisions"] + r["action_items"] + r["open_questions"]]
    assert all(q and q in SAMPLES["Pricing check-in"] for q in quotes), quotes
    assert set(r) == {"summary", "decisions", "action_items", "open_questions"} and r["summary"]
    assert r["decisions"] == []
    assert r["action_items"] == [{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday",
                                  "quote": "I'll check the pricing page by Friday."}]
    assert any("redesign" in q["text"].lower() for q in r["open_questions"])
    assert all(set(q) == {"text", "quote"} for q in r["open_questions"])


def test_example_results_initial_state():
    assert len(EXAMPLE_RESULTS) > 0
    assert "Pricing check-in" in EXAMPLE_RESULTS
