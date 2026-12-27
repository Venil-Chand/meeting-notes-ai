from meeting_notes.commitments import find_accepted_requests


def test_find_accepted_requests_name_at_end():
    """Test that requests with the name at the end are recognized."""
    transcript = "Alex: Can you update the FAQ, Sam?\nSam: Of course."
    result = find_accepted_requests(transcript)
    assert len(result) == 1
    assert result[0]["task"] == "Update the FAQ"
    assert result[0]["owner"] == "Sam"
    assert result[0]["quote"] == "Can you update the FAQ, Sam?"


def test_find_accepted_requests_name_at_start():
    """Test that requests with the name at the start still work."""
    transcript = "Alex: Sam, can you call the bank?\nSam: Sure."
    result = find_accepted_requests(transcript)
    assert len(result) == 1
    assert result[0]["owner"] == "Sam"
    assert result[0]["task"] == "Call the bank"


def test_find_accepted_requests_wrong_speaker():
    """Test that requests are not accepted if the wrong person responds."""
    transcript = "Alex: Could you call the bank, Sam?\nPriya: Sure."
    result = find_accepted_requests(transcript)
    assert result == []
