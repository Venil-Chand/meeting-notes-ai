from meeting_notes.commitments import commitment_hints


def test_commitment_hints_first_person():
    transcript = "Priya: I'll book the room."
    expected = "- Priya: I'll book the room."
    assert commitment_hints(transcript) == expected


def test_commitment_hints_no_commitments():
    transcript = "Alex: Hello."
    expected = ""
    assert commitment_hints(transcript) == expected


def test_commitment_hints_multiple_commitments():
    transcript = """Alice: I'll send the report.
Bob: I will review it."""
    expected = "- Alice: I'll send the report.\n- Bob: I will review it."
    assert commitment_hints(transcript) == expected
