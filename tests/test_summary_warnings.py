import pytest
from meeting_notes.summary_checks import summary_warnings


def test_summary_warnings_combined():
    """Test that summary_warnings combines all three checks into readable warnings."""
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."'
    w = summary_warnings("The team decided to redesign the website by the 3rd with Jordan.", t)
    
    assert any("3" in x and "number" in x.lower() for x in w), f"Expected number warning, got {w}"
    assert any("Jordan" in x for x in w), f"Expected Jordan warning, got {w}"
    assert any("certain" in x.lower() for x in w), f"Expected certain warning, got {w}"


def test_summary_warnings_empty_when_all_supported():
    """Test that summary_warnings returns empty list when all checks pass."""
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."'
    result = summary_warnings("Priya will check the pricing page by Friday.", t)
    
    assert result == [], f"Expected empty list, got {result}"


def test_summary_warnings_order():
    """Test that warnings are returned in correct order: numbers, names, overstated."""
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."'
    w = summary_warnings("The team decided to redesign the website by the 3rd with Jordan.", t)
    
    number_idx = next((i for i, x in enumerate(w) if "number" in x.lower()), None)
    jordan_idx = next((i for i, x in enumerate(w) if "Jordan" in x), None)
    certain_idx = next((i for i, x in enumerate(w) if "certain" in x.lower()), None)
    
    assert number_idx is not None and jordan_idx is not None and certain_idx is not None
    assert number_idx < jordan_idx < certain_idx
