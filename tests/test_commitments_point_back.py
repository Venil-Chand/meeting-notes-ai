from meeting_notes.commitments import find_commitments, find_accepted_requests


def test_find_commitments_skips_do_that():
    transcript = "Sam: OK, I'll do that.\nMia: I'll take care of it by Friday."
    assert find_commitments(transcript) == []


def test_find_commitments_skips_make_it_by_tomorrow():
    transcript = "Sam: I will make it by tomorrow. Sure, I'll move it to Friday."
    assert find_commitments(transcript) == []


def test_find_accepted_requests_skips_do_that():
    transcript = "Alex: Sam, can you do that?\nSam: Sure."
    assert find_accepted_requests(transcript) == []


def test_find_commitments_keeps_named_tasks():
    transcript = "Mia: I'll do the slides. OK, I'll move the desk."
    result = [c["task"] for c in find_commitments(transcript)]
    assert result == ["Do the slides", "Move the desk"]
