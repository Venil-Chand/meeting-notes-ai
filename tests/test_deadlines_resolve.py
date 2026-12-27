from meeting_notes.deadlines import resolve_deadline


def test_resolve_deadline_with_that_s():
    t = "Priya: I'll send it by next Friday, that's 5 February 2027.\nAlex: Great."
    assert resolve_deadline("next Friday", t) == "next Friday (5 February 2027)"


def test_resolve_deadline_with_which_is():
    t = "Priya: I'll send it by next Friday, which is 5 February 2027.\nAlex: Great."
    assert resolve_deadline("next Friday", t) == "next Friday (5 February 2027)"


def test_resolve_deadline_with_i_e():
    t = "Priya: I'll send it by next Friday, i.e. 5 February 2027.\nAlex: Great."
    assert resolve_deadline("next Friday", t) == "next Friday (5 February 2027)"


def test_resolve_deadline_with_paren():
    t = "Priya: I'll send it by next Friday (5 February).\nAlex: Great."
    assert resolve_deadline("next Friday", t) == "next Friday (5 February)"
