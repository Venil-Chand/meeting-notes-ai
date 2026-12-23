from meeting_notes.commitments import all_commitments


def test_all_commitments_basic():
    t = "Alex: Jordan will draft the plan.\nAlex: Sam, can you update the FAQ?\nSam: Sure.\nPriya: I'll book the room. I'll book the room."
    result = [(c["owner"], c["task"]) for c in all_commitments(t)]
    assert result == [("Jordan", "Draft the plan"), ("Sam", "Update the FAQ"), ("Priya", "Book the room")]


def test_all_commitments_empty():
    t = ""
    result = all_commitments(t)
    assert result == []


def test_all_commitments_duplicates_removed():
    t = "Alex: Jordan will draft the plan.\nAlex: Jordan will draft the plan."
    result = [(c["owner"], c["task"]) for c in all_commitments(t)]
    assert len(result) == 1
    assert result[0] == ("Jordan", "Draft the plan")


def test_all_commitments_order_preserved():
    t = "Alex: Jordan will draft the plan.\nPriya: I'll book the room."
    result = [(c["owner"], c["task"]) for c in all_commitments(t)]
    assert result == [("Jordan", "Draft the plan"), ("Priya", "Book the room")]


def test_all_commitments_with_assignments():
    t = "Alex: Jordan will draft the plan.\nAlex: Sam, can you update the FAQ?\nSam: Sure.\nPriya: I'll book the room."
    result = [(c["owner"], c["task"]) for c in all_commitments(t)]
    assert len(result) == 3
    assert ("Jordan", "Draft the plan") in result
    assert ("Sam", "Update the FAQ") in result
    assert ("Priya", "Book the room") in result
