import pytest
from meeting_notes.samples import get_sample, SAMPLES


def test_get_existing_sample():
    assert get_sample("Pricing check-in") == SAMPLES["Pricing check-in"]


def test_get_unknown_sample_raises_keyerror_with_all_names():
    with pytest.raises(KeyError) as exc_info:
        get_sample("No such meeting")
    error_message = str(exc_info.value)
    for name in SAMPLES:
        assert name in error_message, f"Sample name '{name}' missing from KeyError message."


def test_get_unknown_sample_raises_keyerror_for_all_samples():
    unknown_name = "Non-existent sample"
    with pytest.raises(KeyError) as exc_info:
        get_sample(unknown_name)
    # Ensure the error message includes all available samples
    error_message = str(exc_info.value)
    for name in SAMPLES:
        assert name in error_message, f"Sample name '{name}' missing from KeyError message."
