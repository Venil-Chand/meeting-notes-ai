from meeting_notes.speakers import speaker_names


def test_speaker_names_basic():
    assert speaker_names("Alex: a\nPriya: b\nAlex: c") == ["Alex", "Priya"]


def test_speaker_names_empty():
    assert speaker_names("") == []


def test_speaker_names_single():
    assert speaker_names("Alice: hello") == ["Alice"]
