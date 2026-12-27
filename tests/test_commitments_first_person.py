from meeting_notes.commitments import find_commitments


def test_find_commitments_basic():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nSam: I will send the slides tomorrow. Thanks all.'
    assert find_commitments(t) == [
        {"task": "Check the pricing page by Friday", "owner": "Priya", "quote": "I'll check the pricing page by Friday."},
        {"task": "Send the slides tomorrow", "owner": "Sam", "quote": "I will send the slides tomorrow."}
    ]


def test_find_commitments_empty():
    assert find_commitments("") == []


def test_find_commitments_i_can_take():
    transcript = 'Mia: I can take the notes.'
    result = find_commitments(transcript)
    assert [c["task"] for c in result] == ["Take the notes"]


def test_find_commitments_incomplete_task():
    transcript = 'Sam: I will ... let me think.'
    assert find_commitments(transcript) == []
