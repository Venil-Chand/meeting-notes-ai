from meeting_notes.commitments import find_commitments


def test_find_commitments_filters_hedged_and_questions():
    """Test that hedged phrases and questions are not returned as commitments."""
    transcript = (
        "Sam: I'll think about it. I'll be honest, it is hard. I'll try to join. I'll see.\n"
        "Alex: Will I need a laptop?\n"
        "Mia: I'll have to check. I'll let you know. I will not come. I will never do that again.\n"
        "Priya: I'll book the room. I'll have the numbers by Monday."
    )
    
    result = find_commitments(transcript)
    owners_tasks = [(c["owner"], c["task"]) for c in result]
    
    assert owners_tasks == [("Priya", "Book the room"), ("Priya", "Have the numbers by Monday")]


def test_find_commitments_plain_have_is_commitment():
    """Test that 'I'll have' without hedging words is a commitment."""
    transcript = "Mia: I'll have the numbers by Monday."
    result = find_commitments(transcript)
    
    assert len(result) == 1
    assert result[0]["task"] == "Have the numbers by Monday"


def test_find_commitments_empty_transcript():
    """Test that empty transcript returns empty list."""
    assert find_commitments("") == []
