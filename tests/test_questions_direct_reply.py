from meeting_notes.questions import answered_later


def test_yes_answers_question():
    t = ("Leo: Who is going to update the price list?\nMia: Good question.\nMia: We dropped the status email, right?\nTom: Yes, everyone was fine with that.\n"
         "Ana: Should we invite the sales team?\nMia: Not sure yet.\nAna: The report stays online only, correct?\nTom: Correct, no printed report.")
    assert not answered_later("Who is going to update the price list?", t), "the later Yes answers another question"
    assert answered_later("We dropped the status email, right?", t)
    assert not answered_later("Should we invite the sales team?", t), "'Not sure' is not 'no'"
    assert answered_later("The report stays online only, correct?", t)


def test_unsure_phrases_no_answer():
    u = "Ana: Can we afford new laptops?\nTom: I don't know, we'll look at the laptops budget next week."
    assert not answered_later("Can we afford new laptops?", u)


def test_yes_variants_and_decision_phrases():
    # Test various yes/no starters and decision phrases in later turns
    t1 = "Alice: Did we finish the report?\nBob: Yes, it is done."
    assert answered_later("Did we finish the report?", t1)
    
    t2 = "Alice: Did we finish the report?\nBob: No, not yet."
    assert answered_later("Did we finish the report?", t2)
    
    t3 = "Alice: Did we finish the report?\nBob: Yeah, sure."
    assert answered_later("Did we finish the report?", t3)
    
    t4 = "Alice: Did we finish the report?\nBob: Definitely."
    assert answered_later("Did we finish the report?", t4)
    
    t5 = "Alice: Should we use Python?\nBob: Yes, let's go with that."
    assert answered_later("Should we use Python?", t5)
    
    t6 = "Alice: Should we use Python?\nBob: No, agreed."
    assert answered_later("Should we use Python?", t6)
