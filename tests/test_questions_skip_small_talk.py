from meeting_notes.questions import find_questions, is_small_talk


def test_find_questions_excludes_small_talk():
    transcript = "Alex: Can everyone hear me? How are you all?\nPriya: Any questions? Who owns QA?"
    result = find_questions(transcript)
    assert result == [("Priya", "Who owns QA?")]


def test_is_small_talk_recognizes_patterns():
    assert is_small_talk("How are you?") is True
    assert is_small_talk("Can everyone hear me?") is True
    assert is_small_talk("Any questions?") is True
    assert is_small_talk("Who owns QA?") is False


def test_find_questions_with_mixed_content():
    transcript = "Speaker: Hello! How are you?\nAnother: What's the plan?"
    result = find_questions(transcript)
    assert len(result) == 1
    assert result[0] == ("Another", "What's the plan?")
