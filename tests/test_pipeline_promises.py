def test_t0130_14():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.pipeline import clean_notes
    t = "Alex: I'll handle the onboarding by Friday.\nJordan: Actually, I will take the invitations.\nKim: Maybe we should redesign the website."
    notes = MeetingNotes(decisions=[{"text": "Handle the onboarding", "quote": "I'll handle the onboarding by Friday."}, {"text": "Take the invitations", "quote": "Actually, I will take the invitations."},
                                    {"text": "Redesign the website", "quote": "Maybe we should redesign the website."}],
                         action_items=[{"task": "Handle the client onboarding", "owner": "Alex", "deadline": "Friday", "quote": "I'll handle the onboarding by Friday."}])
    out = clean_notes(notes, t)
    assert [d.text for d in out.not_decided] == ["Redesign the website"] and out.decisions == [], (out.not_decided, out.decisions)
    found = [(a.task, a.owner) for a in out.action_items]
    assert found == [("Handle the client onboarding", "Alex"), ("Take the invitations", "Jordan")], found
    assert len(notes.action_items) == 1, "the given notes must not change"
