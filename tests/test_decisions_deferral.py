from meeting_notes.decisions import is_deferral


def test_is_deferral_with_revisit():
    assert is_deferral("Let's decide about the redesign after that.")


def test_is_deferral_with_park_it():
    assert is_deferral("We'll revisit pricing next week.")


def test_is_deferral_with_undecided():
    assert is_deferral("Let's park it for now.")


def test_is_deferral_with_disagree():
    assert is_deferral("We're still undecided about the venue.")
