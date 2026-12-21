import pytest
from meeting_notes.samples import SAMPLES, sample_names


def test_sample_names_order():
    assert sample_names() == list(SAMPLES)
    assert sample_names()[0] == "Pricing check-in"


def test_pricing_check_in_content():
    pricing = SAMPLES["Pricing check-in"]
    lines = [
        'Alex: "Maybe we should redesign the website."',
        'Priya: "I\'ll check the pricing page by Friday."',
        'Alex: "Let\'s decide about the redesign after that."'
    ]
    for line in lines:
        assert line in pricing, line


def test_sample_names_returns_list():
    result = sample_names()
    assert isinstance(result, list)
    assert len(result) == 4
