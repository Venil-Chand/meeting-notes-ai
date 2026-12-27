def test_t0126_r1():
    from meeting_notes.pipeline import clean_notes
    from meeting_notes.models import MeetingNotes
    n = MeetingNotes(decisions=[{"text": "Redesign the website", "quote": "Maybe we should redesign the website."}],
                     open_questions=[{"text": "Should we redesign the website?", "quote": ""}])
    assert [q.text for q in clean_notes(n, "").open_questions] == ["Should we redesign the website?"]
    m = MeetingNotes(decisions=[{"text": "Move the launch", "quote": "What if we moved the launch?"}], open_questions=[{"text": "Who owns QA?"}])
    assert [q.text for q in clean_notes(m, "").open_questions] == ["Who owns QA?", "Undecided: Move the launch"]
