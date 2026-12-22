import pytest
from meeting_notes.summary_checks import hedged_sentences


def test_hedged_sentences_basic():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nSam: I\'m not sure the budget covers it. We might need more time.'
    assert hedged_sentences(t) == ["Maybe we should redesign the website.", "I'm not sure the budget covers it.", "We might need more time."]


def test_hedged_sentences_no_hedges():
    assert hedged_sentences("Alex: We ship on Monday.") == []


def test_hedged_sentences_could():
    t = 'Sam: Could you send me the report?'
    assert hedged_sentences(t) == ["Could you send me the report?"]


def test_hedged_sentences_what_if():
    t = 'Alex: What if we delay the launch?'
    assert hedged_sentences(t) == ["What if we delay the launch?"]


def test_hedged_sentences_maybe_case_insensitive():
    t = 'Sam: MAYBE we should wait.'
    assert hedged_sentences(t) == ["MAYBE we should wait."]


def test_hedged_sentences_multiple_sentences():
    t = 'Alex: Maybe this works. Possibly that fails. Perhaps both are true.'
    assert len(hedged_sentences(t)) == 3
