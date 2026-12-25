from meeting_notes.samples import SAMPLES, sample_names


def test_sample_count_and_order():
    assert len(SAMPLES) >= 3
    assert sample_names()[0] == "Pricing check-in"


def test_sample_content_formatting():
    for name, text in SAMPLES.items():
        lines = [l for l in text.splitlines() if l.strip()]
        assert len(lines) >= 3, f"Sample '{name}' has fewer than 3 non-empty lines."
        assert all(": " in l for l in lines), f"Sample '{name}' contains a line without ': '."


def test_sample_names_function():
    names = sample_names()
    assert "Pricing check-in" in names
    assert "Launch planning" in names
    assert "Support rota" in names
