import pytest
from meeting_notes.samples import sample_names, SAMPLES
from meeting_notes.examples import EXAMPLE_RESULTS, example_result


def test_example_results_keys_match_samples():
    assert set(EXAMPLE_RESULTS) == set(sample_names())


@pytest.mark.parametrize("name", sample_names())
def test_example_result_structure(name):
    r = example_result(name)
    assert set(r) == {"summary", "decisions", "action_items", "open_questions"}, name
    
    quotes = [x["quote"] for key in ("decisions", "action_items", "open_questions") for x in r[key] if x["quote"]]
    wrong = [q for q in quotes if q not in SAMPLES[name]]
    assert not wrong, f"{name}: these quotes are not copied word for word from the sample: {wrong}"
    
    wrong_keys = [x for x in r["decisions"] + r["open_questions"] if set(x) != {"text", "quote"}]
    assert not wrong_keys, f"{name}: every decision and open question has exactly the keys text and quote: {wrong_keys}"
    
    wrong_keys = [x for x in r["action_items"] if set(x) != {"task", "owner", "deadline", "quote"}]
    assert not wrong_keys, f"{name}: every action item has exactly the keys task, owner, deadline and quote: {wrong_keys}"
    
    wrong_values = [x for x in r["action_items"] if not (x["task"] and x["owner"] and x["deadline"])]
    assert not wrong_values, f"{name}: write 'Unassigned' for a missing owner and 'Not specified' for a missing deadline, never None: {wrong_values}"


def test_example_result_returns_deep_copy():
    name = "Pricing check-in"
    r1 = example_result(name)
    r2 = example_result(name)
    assert r1 is not r2
    assert r1 == r2
