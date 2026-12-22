import pytest
from meeting_notes.quotes import quote_speaker


def test_quote_speaker_finds_priya():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."'
    assert quote_speaker("I'll check the pricing page", t) == "Priya"


def test_quote_speaker_finds_alex():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."'
    assert quote_speaker("redesign the website", t) == "Alex"


def test_quote_speaker_returns_none_when_not_found():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."'
    assert quote_speaker("nobody said this", t) is None
