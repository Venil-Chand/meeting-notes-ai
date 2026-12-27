import pytest
from meeting_notes.decisions import is_confirmed_decision, classify_statement
from meeting_notes.pipeline import clean_notes
from meeting_notes.models import MeetingNotes


@pytest.mark.parametrize("text", [
    "OK, we'll go with Birch.",
    "We're going with the blue logo.",
    "And we stick with Acme for hosting.",
    "We stay with the old supplier.",
    "No, we keep the phone field.",
    "The short one, that's settled.",
    "That's final.",
    "Good, Tuesday it is.",
    "The green cover it is!",
    "We\u2019ll go with Birch."
])
def test_everyday_confirmed_decisions(text):
    assert is_confirmed_decision(text), f"Expected True for: {text!r}"
    assert classify_statement(text) == "decision", (f"{text!r} -> {classify_statement(text)}")


@pytest.mark.parametrize("text", [
    "We keep losing customers.",
    "If they lower the price, we'll go with Birch.",
    "Should we keep the phone line?",
    "We could stay with Acme.",
    "Maybe we stick with Acme.",
    "Do we go with Birch?",
    "That's how it is.",
    "I like the red logo."
])
def test_not_confirmed_decisions(text):
    assert not is_confirmed_decision(text), f"Expected False for: {text!r}"


def test_agreed_vs_decided_against():
    assert is_confirmed_decision("We agreed to use the blue logo.")
    assert not is_confirmed_decision("We decided against the move.")


def test_clean_notes_keep_phone_field():
    notes = clean_notes(
        MeetingNotes(decisions=[{"text": "Keep the phone field", "quote": "No, we keep the phone field."}]), 
        "Ann: Drop the phone field?\nKim: No, we keep the phone field."
    )
    assert [d.text for d in notes.decisions] == ["Keep the phone field"]
    assert not notes.warnings
