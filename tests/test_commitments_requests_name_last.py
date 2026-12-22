import pytest
from meeting_notes.commitments import find_accepted_requests


def test_find_accepted_requests_can_you_task_name():
    """Test that 'Can you <task>, <Name>?' is matched when accepted by Name."""
    transcript = "Alex: Can you update the FAQ, Sam?\nSam: Of course."
    result = find_accepted_requests(transcript)
    assert len(result) == 1
    assert result[0] == {"task": "Update the FAQ", "owner": "Sam", "quote": "Can you update the FAQ, Sam?"}


def test_find_accepted_requests_could_you_task_name():
    """Test that 'Could you <task>, <Name>?' is matched when accepted by Name."""
    transcript = "Alex: Could you review the code, Maria?\nMaria: Will do."
    result = find_accepted_requests(transcript)
    assert len(result) == 1
    assert result[0] == {"task": "Review the code", "owner": "Maria", "quote": "Could you review the code, Maria?"}


def test_find_accepted_requests_would_you_task_name():
    """Test that 'Would you <task>, <Name>?' is matched when accepted by Name."""
    transcript = "Alex: Would you send the report, John?\nJohn: Sure."
    result = find_accepted_requests(transcript)
    assert len(result) == 1
    assert result[0] == {"task": "Send the report", "owner": "John", "quote": "Would you send the report, John?"}


def test_find_accepted_requests_name_not_accepting():
    """Test that request is not matched when Name does not accept."""
    transcript = "Alex: Can you update the FAQ, Sam?\nSam: No, I can't."
    result = find_accepted_requests(transcript)
    assert len(result) == 0


def test_find_accepted_requests_different_person_accepts():
    """Test that request is not matched when someone else accepts."""
    transcript = "Alex: Can you update the FAQ, Sam?\nJohn: Of course."
    result = find_accepted_requests(transcript)
    assert len(result) == 0


def test_find_accepted_requests_empty_transcript():
    """Test that empty transcript returns empty list."""
    assert find_accepted_requests("") == []
