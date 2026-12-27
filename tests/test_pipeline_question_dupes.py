def test_t0126_r1():
    from meeting_notes.pipeline import clean_notes
    from meeting_notes.models import MeetingNotes
    n = MeetingNotes(decisions=[{"text": "Redesign the website", "quote": "Maybe we should redesign the website."}],
                     open_questions=[{"text": "Should we redesign the website?", "quote": ""}])
    assert [q.text for q in clean_notes(n, "").open_questions] == ["Should we redesign the website?"]
    m = MeetingNotes(decisions=[{"text": "Move the launch", "quote": "What if we moved the launch?"}], open_questions=[{"text": "Who owns QA?"}])
    assert [q.text for q in clean_notes(m, "").open_questions] == ["Who owns QA?", "Undecided: Move the launch"]


def test_t0126_r2():
    from meeting_notes.pipeline import clean_notes
    from meeting_notes.models import MeetingNotes
    
    # Test that duplicate key words prevent adding undecided question
    n = MeetingNotes(decisions=[{"text": "Redesign the website", "quote": ""}],
                     open_questions=[{"text": "Should we redesign the website?", "quote": ""}])
    result = clean_notes(n, "")
    texts = [q.text for q in result.open_questions]
    assert len(texts) == 1 and texts[0] == "Should we redesign the website?"


def test_t0126_r3():
    from meeting_notes.pipeline import clean_notes
    from meeting_notes.models import MeetingNotes
    
    # Test that no existing open question shares key words, so undecided is added
    n = MeetingNotes(decisions=[{"text": "Redesign the website", "quote": ""}],
                     open_questions=[{"text": "Who owns QA?", "quote": ""}])
    result = clean_notes(n, "")
    texts = [q.text for q in result.open_questions]
    assert len(texts) == 1 and texts[0] == "Who owns QA?"


def test_t0126_r4():
    from meeting_notes.pipeline import clean_notes
    from meeting_notes.models import MeetingNotes
    
    # Test with empty open questions list
    n = MeetingNotes(decisions=[{"text": "Redesign the website", "quote": ""}],
                     open_questions=[])
    result = clean_notes(n, "")
    texts = [q.text for q in result.open_questions]
    assert len(texts) == 0


def test_t0126_r5():
    from meeting_notes.pipeline import clean_notes
    from meeting_notes.models import MeetingNotes
    
    # Test with no decisions
    n = MeetingNotes(decisions=[],
                     open_questions=[{"text": "Who owns QA?", "quote": ""}])
    result = clean_notes(n, "")
    texts = [q.text for q in result.open_questions]
    assert len(texts) == 1 and texts[0] == "Who owns QA?"
