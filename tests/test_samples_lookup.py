from meeting_notes.samples import get_sample, SAMPLES


def test_get_existing_sample():
    assert get_sample("Pricing check-in") == SAMPLES["Pricing check-in"]


def test_get_unknown_sample_raises_keyerror_with_all_names():
    try:
        get_sample("No such meeting")
    except KeyError as e:
        error_message = str(e)
        for name in SAMPLES:
            assert name in error_message, f"Sample '{name}' missing from error message: {error_message}"
    else:
        raise AssertionError("Unknown names must raise KeyError")


def test_get_sample_returns_transcript():
    transcript = get_sample("Launch planning")
    assert isinstance(transcript, str)
    assert "Jordan" in transcript
