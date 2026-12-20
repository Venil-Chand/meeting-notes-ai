import pytest
from meeting_notes.quotes import quote_in_transcript


def test_exact_match():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: “I’ll check the pricing page by Friday.”'
    assert quote_in_transcript("I'll check the pricing page by Friday.", t)


def test_tolerance_case_spacing_curly_quotes():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: “I’ll check the pricing page by Friday.”'
    assert quote_in_transcript("i’ll  check the pricing\npage", t)


def test_no_match_different_content():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: “I’ll check the pricing page by Friday.”'
    assert not quote_in_transcript("I'll redesign the website", t)


def test_empty_quote():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: “I’ll check the pricing page by Friday.”'
    assert not quote_in_transcript("", t)
