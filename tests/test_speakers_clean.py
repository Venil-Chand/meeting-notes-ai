import pytest
from meeting_notes.speakers import clean_speaker, split_turns


def test_clean_speaker_all_caps():
    assert clean_speaker("ALEX") == "Alex"


def test_clean_speaker_with_role():
    assert clean_speaker("Priya (Finance)") == "Priya"


def test_clean_speaker_mixed_case():
    assert clean_speaker("  Dr. Lee ") == "Dr. Lee"


def test_split_turns_normalizes_labels():
    turns = split_turns("ALEX: hi\nPriya (Finance): yes")
    speakers = [s for s, _ in turns]
    assert speakers == ["Alex", "Priya"]
