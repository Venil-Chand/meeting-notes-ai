from meeting_notes.commitments import all_commitments

def test_all_commitments_basic():
    t = "Alex: Jordan will draft the plan.\nAlex: Sam, can you update the FAQ?\nSam: Sure.\nPriya: I'll book the room. I'll book the room.\nJordan: Fine. We'll send the recap."
    result = [(c["owner"], c["task"]) for c in all_commitments(t)]
    assert result == [("Jordan", "Draft the plan"), ("Sam", "Update the FAQ"), ("Priya", "Book the room"), ("Unassigned", "Send the recap")]

def test_all_commitments_empty_transcript():
    assert all_commitments("") == []

def test_all_commitments_order_preserved():
    t = "A: I'll do X.\nB: I'll do Y."
    result = [(c["owner"], c["task"]) for c in all_commitments(t)]
    assert result == [("A", "Do X"), ("B", "Do Y")]
