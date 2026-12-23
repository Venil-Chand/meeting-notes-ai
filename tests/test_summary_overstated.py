import pytest
from meeting_notes.summary_checks import overstated


def test_overstated_decided_redesign():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nAlex: "Let\'s decide about the redesign after that."'
    assert overstated("The team decided to redesign the website.", t) == ["The team decided to redesign the website."]


def test_overstated_no_decision():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nAlex: "Let\'s decide about the redesign after that."'
    assert overstated("Alex suggested a website redesign; no decision yet.", t) == []


def test_overstated_future_action():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nAlex: "Let\'s decide about the redesign after that."'
    assert overstated("Priya will check the pricing page by Friday.", t) == []


def test_overstated_multiple_sentences():
    t = 'Speaker1: "Maybe we should update the budget."\nSpeaker2: "I think the numbers are okay."'
    summary = "We decided to update the budget. The team agreed on new figures."
    result = overstated(summary, t)
    assert len(result) == 1
    assert result[0] == "We decided to update the budget."


def test_overstated_no_shared_key_words():
    t = 'Speaker1: "Maybe we should redesign the website."\nSpeaker2: "I think the numbers are okay."'
    summary = "The team decided to launch a rocket ship."
    assert overstated(summary, t) == []
