import pytest
from meeting_notes.commitments import find_commitments


def test_find_commitments_basic():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nSam: I will send the slides tomorrow. Thanks all.'
    result = find_commitments(t)
    
    assert len(result) == 2
    assert result[0] == {
        "task": "Check the pricing page by Friday",
        "owner": "Priya",
        "quote": "I'll check the pricing page by Friday."
    }
    assert result[1] == {
        "task": "Send the slides tomorrow",
        "owner": "Sam",
        "quote": "I will send the slides tomorrow."
    }


def test_find_commitments_empty():
    assert find_commitments("") == []


def test_find_commitments_no_first_person():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "Let\'s check the pricing page."\nSam: "Thanks all."'
    result = find_commitments(t)
    assert result == []
