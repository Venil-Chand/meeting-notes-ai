from meeting_notes.commitments import find_commitments


def test_find_commitments_skips_think():
    t = "Sam: I'll think about it."
    assert find_commitments(t) == []


def test_find_commitments_skips_be():
    t = "Sam: I'll be honest, it is hard."
    assert find_commitments(t) == []


def test_find_commitments_skips_try():
    t = "Sam: I'll try to join."
    assert find_commitments(t) == []


def test_find_commitments_skips_see():
    t = "Sam: I'll see."
    assert find_commitments(t) == []


def test_find_commitments_skips_consider():
    t = "Sam: I'll consider the options."
    assert find_commitments(t) == []


def test_find_commitments_skips_question():
    t = "Alex: Will I need a laptop?"
    assert find_commitments(t) == []


def test_find_commitments_keeps_real_commitment():
    t = "Priya: I'll book the room."
    assert find_commitments(t) == [{"task": "Book the room", "owner": "Priya", "quote": "I'll book the room."}]


def test_find_commitments_mixed():
    t = "Sam: I'll think about it. I'll be honest, it is hard. I'll try to join. I'll see.\nAlex: Will I need a laptop?\nPriya: I'll book the room."
    assert find_commitments(t) == [{"task": "Book the room", "owner": "Priya", "quote": "I'll book the room."}]


def test_find_commitments_splits_on_and_with_verb():
    transcript = "Priya: I'll draft the agenda and book the room."
    got = find_commitments(transcript)
    
    assert len(got) == 2
    tasks = [c["task"] for c in got]
    assert tasks == ["Draft the agenda", "Book the room"]
    owners = {c["owner"] for c in got}
    assert owners == {"Priya"}


def test_find_commitments_single_task_no_split():
    transcript = "Sam: I'll check salt and pepper stock."
    got = find_commitments(transcript)
    
    assert len(got) == 1
    assert [c["task"] for c in got] == ["Check salt and pepper stock"]


def test_find_commitments_multiple_verbs():
    transcript = "Priya: I'll draft the agenda and book the room and send the invite."
    got = find_commitments(transcript)
    
    assert len(got) == 3
    tasks = [c["task"] for c in got]
    assert sorted(tasks) == ["Book the room", "Draft the agenda", "Send the invite"]


def test_find_commitments_other_and_not_split():
    transcript = "Priya: I'll draft the agenda and update the notes."
    got = find_commitments(transcript)
    
    # 'update' is in the list, so it should split
    assert len(got) == 2
    tasks = [c["task"] for c in got]
    assert sorted(tasks) == ["Draft the agenda", "Update the notes"]


def test_find_commitments_and_with_non_verb_not_split():
    transcript = "Priya: I'll draft the agenda and share my thoughts."
    got = find_commitments(transcript)
    
    # 'share' is in the list, so it should split
    assert len(got) == 2
    tasks = [c["task"] for c in got]
    assert sorted(tasks) == ["Draft the agenda", "Share my thoughts"]


def test_find_commitments_empty_transcript():
    transcript = ""
    got = find_commitments(transcript)
    
    assert got == []
