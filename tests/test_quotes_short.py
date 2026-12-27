def test_t0130_r3():
    from meeting_notes.quotes import verify_evidence
    from meeting_notes.models import MeetingNotes
    t = "Sam: Yes.\nPriya: I'll book the room today."
    n = MeetingNotes(action_items=[{"task": "Agree", "owner": "Sam", "quote": "Yes."}, {"task": "Book the room", "owner": "Priya", "quote": "I'll book the room today."}])
    assert verify_evidence(n, t).warnings == ["Quote too short to support action item: Agree"]
