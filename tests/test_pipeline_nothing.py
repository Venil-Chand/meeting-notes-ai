def test_t0130_13():
    from meeting_notes.models import MeetingNotes
    from meeting_notes.pipeline import clean_notes
    t = "Ann: We agreed to use the blue logo.\nBen: No tasks on Fridays from now on, OK?"
    notes = MeetingNotes(summary="x", decisions=[{"text": "No decisions were made.", "quote": ""}, {"text": "...", "quote": "..."}, {"text": "Use the blue logo", "quote": "We agreed to use the blue logo."}],
                         action_items=[{"task": "N/A"}, {"task": "None"}, {"task": "-"}, {"task": "...", "owner": "...", "deadline": "...", "quote": "..."}, {"task": "No action items"}, {"task": "Book a room"}],
                         open_questions=[{"text": "No open questions were explicitly stated.", "quote": "N/A"}, {"text": "There are no further questions."}, {"text": "...", "quote": "..."}, {"text": "No tasks on Fridays?", "quote": "No tasks on Fridays from now on, OK?"}])
    out = clean_notes(notes, t)
    assert [d.text for d in out.decisions] == ["Use the blue logo"] and out.not_decided == [], (out.decisions, out.not_decided)
    assert [a.task for a in out.action_items] == ["Book a room"], out.action_items
    assert "No tasks on Fridays?" in [q.text for q in out.open_questions] and not [q.text for q in out.open_questions if "open questions" in q.text or "further" in q.text or q.text == "..."], out.open_questions
