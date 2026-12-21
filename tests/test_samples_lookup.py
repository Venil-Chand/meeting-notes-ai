from meeting_notes.samples import get_sample, SAMPLES


def test_get_known_sample():
    assert get_sample("Pricing check-in") == SAMPLES["Pricing check-in"]


def test_get_unknown_sample_raises_keyerror_with_all_names():
    try:
        get_sample("No such meeting")
    except KeyError as e:
        assert all(name in str(e) for name in SAMPLES)
    else:
        raise AssertionError("unknown names must raise KeyError")
