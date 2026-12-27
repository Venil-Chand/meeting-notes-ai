from meeting_notes.commitments import find_accepted_requests


def test_find_accepted_requests_simple():
    t = "Alex: Sam, can you update the FAQ?\nSam: Sure, will do.\nAlex: Priya, could you book a room?\nPriya: Sorry, I can't this week."
    result = find_accepted_requests(t)
    assert len(result) == 1
    assert result[0] == {"task": "Update the FAQ", "owner": "Sam", "quote": "Sam, can you update the FAQ?"}


def test_find_accepted_requests_no_match():
    t = "Alex: Sam, can you help?"
    assert find_accepted_requests(t) == []


def test_find_accepted_requests_declined():
    t = "Alex: Mia, can you call the bank?\nMia: Yesterday I was ill."
    assert find_accepted_requests(t) == [], "Yesterday is not yes"


def test_find_accepted_requests_multiple_acceptances():
    t = """Alex: Sam, can you update the FAQ?
Sam: Sure, will do.
Alex: Priya, could you book a room?
Priya: Of course, I'll handle it."""
    result = find_accepted_requests(t)
    assert len(result) == 2
    assert result[0]["owner"] == "Sam"
    assert result[1]["owner"] == "Priya"
