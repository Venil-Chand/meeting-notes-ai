def test_t0131_r2():
    from meeting_notes.questions import dedupe_questions
    from meeting_notes.models import OpenQuestion
    qs = [OpenQuestion(text="Who owns QA?"), OpenQuestion(text=" who owns  qa? "), OpenQuestion(text="When do we ship?")]
    assert [q.text for q in dedupe_questions(qs)] == ["Who owns QA?", "When do we ship?"]
