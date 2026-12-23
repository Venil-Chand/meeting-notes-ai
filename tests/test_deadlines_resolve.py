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


def test_resolve_deadline_with_parenthesis():
    t = "Priya: I'll send it by next Friday (5 February 2027).\nAlex: Great."
    assert resolve_deadline("next Friday", t) == "next Friday (5 February 2027)"


def test_resolve_deadline_without_date():
    t = "Priya: I'll send it by next Friday.\nAlex: Great."
    assert resolve_deadline("next Friday", t) == "next Friday"


def test_resolve_deadline_not_specified():
    t = "Priya: I'll send it by next Friday, that's 5 February 2027.\nAlex: Great."
    assert resolve_deadline("Not specified", t) == "Not specified"


def test_resolve_deadline_with_which_is_short_date():
    t = "Priya: I'll send it by next Friday, which is 3 March.\nAlex: Great."
    assert resolve_deadline("next Friday", t) == "next Friday (3 March)"


def test_resolve_deadline_with_i_e_numeric():
    t = "Priya: I'll send it by next Friday, i.e. 2027-03-03.\nAlex: Great."
    assert resolve_deadline("next Friday", t) == "next Friday (2027-03-03)"


def test_resolve_deadline_with_parenthesis_short_date():
    t = "Priya: I'll send it by next Friday (February 5, 2027).\nAlex: Great."
    assert resolve_deadline("next Friday", t) == "next Friday (February 5, 2027)"


def test_resolve_deadline_with_that_s_numeric():
    t = "Priya: I'll send it by next Friday, that's 3/4/2027.\nAlex: Great."
    assert resolve_deadline("next Friday", t) == "next Friday"


def test_resolve_deadline_with_bare_month():
    t = "Priya: I'll send it by next Friday, that's March.\nAlex: Great."
    assert resolve_deadline("next Friday", t) == "next Friday"
