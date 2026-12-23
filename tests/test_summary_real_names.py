import pytest
from meeting_notes.summary_checks import unknown_names, summary_warnings


def test_unknown_names_ignores_sentence_starting_words():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert unknown_names("Meeting notes for a pricing discussion. Whether to redesign the website is still open.", t) == []


def test_unknown_names_ignores_group_words():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert unknown_names("Everyone agreed to wait. Participants will meet again.", t) == []


def test_unknown_names_reports_real_names():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert unknown_names("Helena will check the pricing page. Priya agreed with Jordan.", t) == ["Helena", "Jordan"]


def test_unknown_names_handles_and_connections():
    t = "Alex: Maybe we should redesign the website.\nPriya: I'll check the pricing page by Friday."
    assert unknown_names("Jordan and Priya will meet on Monday.", t) == ["Jordan", "Monday"]
