from meeting_notes.commitments import all_commitments


def test_all_commitments_basic():
    t = "Alex: Jordan will draft the plan.\nAlex: Sam, can you update the FAQ?\nSam: Sure.\nPriya: I'll book the room. I'll book the room.\nJordan: Fine. We'll send the recap."
    assert [(c["owner"], c["task"]) for c in all_commitments(t)] == [("Jordan", "Draft the plan"), ("Sam", "Update the FAQ"), ("Priya", "Book the room"), ("Unassigned", "Send the recap")]


def test_all_commitments_empty():
    t = ""
    assert all_commitments(t) == []


def test_all_commitments_duplicates_removed():
    t = "Alex: I'll do it.\nAlex: I'll do it."
    result = all_commitments(t)
    owners_tasks = [(c["owner"], c["task"]) for c in result]
    assert len(owners_tasks) == 1
    assert owners_tasks[0] == ("Alex", "Do it")


def test_all_commitments_order_by_quote_position():
    t = "Jordan: I'll do X.\nAlex: I'll do Y."
    result = all_commitments(t)
    # Jordan's quote appears first in the transcript, so it should be first in the result
    assert result[0]["owner"] == "Jordan"
    assert result[1]["owner"] == "Alex"
