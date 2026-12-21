import pytest
from meeting_notes.examples import EXAMPLE_RESULTS, example_result


def test_example_result_keys():
    r = example_result("Pricing check-in")
    assert set(r) == {"summary", "decisions", "action_items", "open_questions"}
    assert r["summary"]


def test_example_result_decisions_empty():
    r = example_result("Pricing check-in")
    assert r["decisions"] == []


def test_example_result_action_items():
    r = example_result("Pricing check-in")
    expected = [
        {
            "task": "Check the pricing page",
            "owner": "Priya",
            "deadline": "Friday",
            "quote": "I'll check the pricing page by Friday."
        }
    ]
    assert r["action_items"] == expected


def test_example_result_open_questions_contains_redesign():
    r = example_result("Pricing check-in")
    assert any("redesign" in q["text"].lower() for q in r["open_questions"])


def test_example_result_open_questions_structure():
    r = example_result("Pricing check-in")
    for q in r["open_questions"]:
        assert set(q) == {"text", "quote"}


def test_example_result_returns_deep_copy():
    r1 = example_result("Pricing check-in")
    r2 = example_result("Pricing check-in")
    r1["action_items"].clear()
    assert example_result("Pricing check-in")["action_items"], "example_result must return a copy"
