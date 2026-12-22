import pytest
from meeting_notes.speakers import clean_speaker, split_turns


def test_clean_speaker_removes_role():
    assert clean_speaker("Priya (Finance)") == "Priya"


def test_clean_speaker_normalises_caps():
    assert clean_speaker("ALEX") == "Alex"
    assert clean_speaker("  Dr. Lee ") == "Dr. Lee"


def test_split_turns_with_roles_and_caps():
    transcript = "ALEX: hi\nPriya (Finance): yes"
    speakers = [s for s, _ in split_turns(transcript)]
    assert speakers == ["Alex", "Priya"]
