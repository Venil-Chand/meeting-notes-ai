import pytest
from meeting_notes.samples import get_sample, SAMPLES
from meeting_notes.examples import example_result


def test_office_move_sample_exists():
    t = get_sample("Office move")
    assert "Harbour Street" in t


def test_office_move_example_has_one_decision():
    r = example_result("Office move")
    assert len(r["decisions"]) == 1


def test_office_move_decision_quote_in_transcript():
    t = get_sample("Office move")
    r = example_result("Office move")
    quote = r["decisions"][0]["quote"]
    assert quote in t


def test_office_move_decision_contains_agreed():
    r = example_result("Office move")
    quote = r["decisions"][0]["quote"]
    assert "agreed" in quote.lower()
