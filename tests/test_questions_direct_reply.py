def test_t0131_09():
    from meeting_notes.questions import answered_later
    t = ("Leo: Who is going to update the price list?\nMia: Good question.\nMia: We dropped the status email, right?\nTom: Yes, everyone was fine with that.\n"
         "Ana: Should we invite the sales team?\nMia: Not sure yet.\nAna: The report stays online only, correct?\nTom: Correct, no printed report.")
    assert not answered_later("Who is going to update the price list?", t), "the later Yes answers another question: only the first reply, replies[0], may answer with yes or no. Delete the old yes/no test with startswith from the loop over the replies"
    assert answered_later("We dropped the status email, right?", t)
    assert not answered_later("Should we invite the sales team?", t), "'Not sure yet.' is the first reply and no answer. The next reply, 'Correct, no printed report.', must not count in its place"
    assert answered_later("The report stays online only, correct?", t), "'Correct, ...' is an answer: correct, right and exactly belong to the set of answer words"
    u = "Ana: Can we afford new laptops?\nTom: I don't know, we'll look at the laptops budget next week."
    assert not answered_later("Can we afford new laptops?", u)
