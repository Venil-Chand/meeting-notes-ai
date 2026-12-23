from meeting_notes.samples import sample_names, SAMPLES
from meeting_notes.examples import EXAMPLE_RESULTS, example_result


def test_example_results_keys_match_sample_names():
    assert set(EXAMPLE_RESULTS) == set(sample_names())


def test_all_samples_have_valid_example_results():
    for name in sample_names():
        r = example_result(name)
        assert set(r) == {"summary", "decisions", "action_items", "open_questions"}, f"Missing keys for {name}"
        quotes = [x["quote"] for key in ("decisions", "action_items", "open_questions") for x in r[key] if x["quote"]]
        assert all(q in SAMPLES[name] for q in quotes), f"Quotes not found in sample for {name}"
