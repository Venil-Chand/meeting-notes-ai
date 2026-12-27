from meeting_notes.examples import EXAMPLE_RESULTS, example_result
from meeting_notes.samples import SAMPLES


def test_example_results_structure():
    r = example_result("Pricing check-in")
    assert set(r) == {"summary", "decisions", "action_items", "open_questions"}
    assert r["summary"]
    assert r["decisions"] == []
    assert len(r["action_items"]) == 1
    assert r["action_items"][0]["task"] == "Check the pricing page"
    assert r["action_items"][0]["owner"] == "Priya"
    assert r["action_items"][0]["deadline"] == "Friday"
    assert len(r["open_questions"]) == 1
    assert any("redesign" in q["text"].lower() for q in r["open_questions"])
    assert all(set(q) == {"text", "quote"} for q in r["open_questions"])


def test_quotes_in_sample():
    r = example_result("Pricing check-in")
    quotes = [x["quote"] for x in r["decisions"] + r["action_items"] + r["open_questions"]]
    assert all(q and q in SAMPLES["Pricing check-in"] for q in quotes)


def test_example_result_returns_copy():
    r1 = example_result("Pricing check-in")
    r2 = example_result("Pricing check-in")
    r1["action_items"].clear()
    assert example_result("Pricing check-in")["action_items"], "example_result must return a copy"
