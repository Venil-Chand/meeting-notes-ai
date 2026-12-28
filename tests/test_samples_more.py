from meeting_notes.samples import SAMPLES, sample_names


def test_sample_count():
    assert len(SAMPLES) >= 3


def test_first_sample_name():
    assert sample_names()[0] == "Pricing check-in"


def test_all_samples_have_three_lines():
    for name, text in SAMPLES.items():
        lines = [l for l in text.splitlines() if l.strip()]
        assert len(lines) >= 3 and all(": " in l for l in lines), name
