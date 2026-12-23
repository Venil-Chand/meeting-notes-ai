from meeting_notes.questions import find_questions


def test_find_questions_skips_small_talk():
    transcript = "Alex: Can everyone hear me? How are you all?\nPriya: Any questions? Who owns QA?"
    result = find_questions(transcript)
    assert result == [("Priya", "Who owns QA?")]


def test_find_questions_keeps_real_questions():
    transcript = "Bob: What is the deadline?\nAlice: When does it end?"
    result = find_questions(transcript)
    assert len(result) == 2
    assert ("Bob", "What is the deadline?") in result
    assert ("Alice", "When does it end?") in result


def test_find_questions_handles_empty_transcript():
    result = find_questions("")
    assert result == []
