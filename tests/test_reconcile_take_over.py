def test_t0201_09():
    from meeting_notes.models import ActionItem
    from meeting_notes.reconcile import apply_reassignments
    t = ("Alex: I will handle the client onboarding by Friday.\nSam: I'll send the invitations.\nJordan: Actually, instead of Alex doing it, I will take over the onboarding task.\nKim: I'll take over the phones from Monday.")
    items = [ActionItem(task="Handle the client onboarding", owner="Alex", deadline="Friday", quote="I will handle the client onboarding by Friday."), ActionItem(task="Send the invitations", owner="Sam", quote="I'll send the invitations."),
             ActionItem(task="Take over the onboarding", owner="Jordan", quote="I will take over the onboarding task."), ActionItem(task="Take over the phones", owner="Kim", quote="I'll take over the phones from Monday.")]
    found = [(a.task, a.owner, a.deadline) for a in apply_reassignments(items, t)]
    assert found == [("Handle the client onboarding", "Jordan", "Friday"), ("Send the invitations", "Sam", "Not specified"), ("Take over the phones", "Kim", "Not specified")], found
    assert items[0].owner == "Alex" and len(items) == 4, "the given items must not change"
    assert apply_reassignments([], t) == []
