from meeting_notes.questions import answered_later


def test_question_answered_yes():
    t = ("Alex: Should we move the launch?\n"
         "Priya: Yes, let's move it to May.")
    assert answered_later("Should we move the launch?", t) is True


def test_question_answered_no():
    t = ("Alex: Should we move the launch?\n"
         "Priya: No, we should wait.")
    assert answered_later("Should we move the launch?", t) is True


def test_question_not_answered_same_speaker():
    t = ("Alex: Should we move the launch?\n"
         "Alex: Let me think about it.")
    assert answered_later("Should we move the launch?", t) is False


def test_question_answered_key_word_decision():
    t = ("Alex: Which venue do we book?\n"
         "Sam: We agreed the venue is the library.")
    assert answered_later("Which venue do we book?", t) is True
