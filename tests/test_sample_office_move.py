from meeting_notes.samples import get_sample, SAMPLES
from meeting_notes.examples import example_result


def test_office_move_sample_exists():
    assert "Office move" in SAMPLES


def test_office_move_has_one_decision_with_agreed():
    t = SAMPLES["Office move"]
    r = example_result("Office move")
    assert len(r["decisions"]) == 1
    quote = r["decisions"][0]["quote"]
    assert quote in t
    assert "agreed" in quote.lower()


def test_office_move_decision_keys_and_values():
    r = example_result("Office move")
    dec = r["decisions"][0]
    assert set(dec.keys()) == {"text", "quote"}
    assert not (wrong := [x for x in r["decisions"] + r["open_questions"] if set(x) != {"text", "quote"}])
    assert not (wrong := [x for x in r["action_items"] if set(x) != {"task", "owner", "deadline", "quote"}])
    assert not (wrong := [x for x in r["action_items"] if not (x["task"] and x["owner"] and x["deadline"])])
