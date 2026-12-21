import pytest
from meeting_notes.samples import get_sample, SAMPLES


def test_get_existing_sample():
    transcript = SAMPLES["Pricing check-in"]
    assert get_sample("Pricing check-in") == transcript


def test_get_unknown_sample_raises_keyerror_with_all_names():
    with pytest.raises(KeyError) as exc_info:
        get_sample("No such meeting")
    error_message = str(exc_info.value)
    for name in SAMPLES:
        assert name in error_message, f"Sample name '{name}' missing from KeyError message"


def test_get_sample_returns_correct_transcript():
    assert get_sample("Launch planning") == SAMPLES["Launch planning"]
    assert get_sample("Support rota") == SAMPLES["Support rota"]


def test_get_sample_raises_keyerror_for_empty_string():
    with pytest.raises(KeyError):
        get_sample("")
