from meeting_notes.commitments import find_commitments


def test_find_commitments_with_opening_words():
    t = ("Lucy: Sure, I'll write to the parents by Monday.\nSam: OK, I'll call the bank. No problem, I can take the slides.\nMia: Yes, I will book the hall.")
    got = [(c["owner"], c["task"], c["quote"]) for c in find_commitments(t)]
    assert got == [("Lucy", "Write to the parents by Monday", "Sure, I'll write to the parents by Monday."), ("Sam", "Call the bank", "OK, I'll call the bank."),
                   ("Sam", "Take the slides", "No problem, I can take the slides."), ("Mia", "Book the hall", "Yes, I will book the hall.")], got


def test_find_commitments_with_then_so_and_but():
    then = [(c["task"], c["quote"]) for c in find_commitments("Mia: Then I'll ring the college on Thursday.\nLeo: OK, then I'll ask them. So I'll wait. And it is late.")]
    assert then == [("Ring the college on Thursday", "Then I'll ring the college on Thursday."), ("Ask them", "OK, then I'll ask them."), ("Wait", "So I'll wait.")], then


def test_find_commitments_no_match_for_hedged():
    assert find_commitments("Sam: OK, I'll think about it. OK, will I?") == []
