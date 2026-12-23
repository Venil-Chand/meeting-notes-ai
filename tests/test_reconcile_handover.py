def test_t0201_r2():
    from meeting_notes.reconcile import apply_reassignments
    from meeting_notes.models import ActionItem
    t = "Priya: I'll check the pricing page.\nAlex: Sam, can you take the pricing check instead?\nSam: Sure."
    assert apply_reassignments([ActionItem(task="Check the pricing page", owner="Priya")], t)[0].owner == "Sam"
    t2 = "Priya: I'll check the pricing page.\nAlex: Sam, can you take the pricing check instead?\nSam: Sorry, no time."
    assert apply_reassignments([ActionItem(task="Check the pricing page", owner="Priya")], t2)[0].owner == "Priya"
