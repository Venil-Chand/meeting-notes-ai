import pytest
from meeting_notes.samples import SAMPLES, sample_names


def test_sample_names_order():
    assert sample_names() == list(SAMPLES)
    assert sample_names()[0] == "Pricing check-in"


def test_pricing_transcript_content():
    pricing = SAMPLES["Pricing check-in"]
    for line in (
        'Alex: "Maybe we should redesign the website."',
        "Priya: \"I'll check the pricing page by Friday.\"",
        'Alex: "Let\'s decide about the redesign after that."',
    ):
        assert line in pricing, line


def test_sample_names_returns_list_of_keys():
    names = sample_names()
    assert isinstance(names, list)
    assert all(isinstance(name, str) for name in names)


def test_pricing_transcript_exists():
    assert "Pricing check-in" in SAMPLES
