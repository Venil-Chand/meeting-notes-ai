import pytest
from meeting_notes.summary_checks import unknown_names


def test_known_name_not_flagged():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert unknown_names("Priya will check the pricing page by Friday.", t) == []


def test_unknown_name_jordan_monday():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert unknown_names("Priya and Jordan agreed with Alex on Monday.", t) == ["Jordan", "Monday"]


def test_known_words_not_flagged():
    t = "The team met. Pricing was discussed."
    assert unknown_names("The team met. Pricing was discussed.", t) == []
