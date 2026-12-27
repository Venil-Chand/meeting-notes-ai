from meeting_notes.speakers import clean_speaker, split_turns


def test_clean_speaker_removes_role_and_normalizes_caps():
    assert clean_speaker("ALEX") == "Alex"
    assert clean_speaker("Priya (Finance)") == "Priya"
    assert clean_speaker("  Dr. Lee ") == "Dr. Lee"


def test_split_turns_uses_cleaned_labels():
    result = split_turns("ALEX: hi\nPriya (Finance): yes")
    speakers = [s for s, _ in result]
    assert speakers == ["Alex", "Priya"]


def test_split_turns_preserves_mixed_case_names():
    text = "Dr. Lee: hello"
    result = split_turns(text)
    assert len(result) == 1
    assert result[0][0] == "Dr. Lee"
