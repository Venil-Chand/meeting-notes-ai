def test_t0201_07():
    from meeting_notes.reconcile import reconcile_notes
    from meeting_notes.models import MeetingNotes
    t = ("Priya: I'll check the pricing page by Friday.\nPriya: Sorry, I meant the FAQ page, not the pricing page.\n"
         "Alex: Actually, Sam will take the FAQ check instead.\nSam: I'll book the room.\nAlex: Never mind the room, it's booked.")
    n = MeetingNotes(action_items=[{"task": "Check the pricing page", "owner": "Priya", "deadline": "Friday", "quote": "I'll check the pricing page by Friday."},
                                   {"task": "Book the room", "owner": "Sam", "quote": "I'll book the room."},
                                   {"task": "Check the pricing page", "owner": "Priya", "quote": ""}])
    assert [(a.task, a.owner, a.deadline) for a in reconcile_notes(n, t).action_items] == [("Check the FAQ page", "Sam", "Friday")]
