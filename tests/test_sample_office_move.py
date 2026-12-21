from meeting_notes.samples import get_sample, SAMPLES
from meeting_notes.examples import example_result


def test_office_move_sample_exists():
    t = SAMPLES["Office move"]
    assert "agreed" in t.lower()


def test_office_move_example_has_one_decision():
    r = example_result("Office move")
    assert len(r["decisions"]) == 1
    quote = r["decisions"][0]["quote"]
    assert quote in SAMPLES["Office move"]
    assert "agreed" in quote.lower()


def test_office_move_example_quotes_match_sample():
    t = SAMPLES["Office move"]
    r = example_result("Office move")
    for item in r.get("decisions", []):
        assert item["quote"] in t
