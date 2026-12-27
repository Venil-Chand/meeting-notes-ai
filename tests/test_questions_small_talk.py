from meeting_notes.questions import is_small_talk


def test_is_small_talk_positive_cases():
    """Test that small talk phrases are recognised."""
    assert is_small_talk("Can you see my screen?")
    assert is_small_talk("Ready?")
    assert is_small_talk("How are you all?")
    assert is_small_talk("Any questions?")


def test_is_small_talk_negative_case():
    """Test that non-small talk questions are not recognised."""
    assert not is_small_talk("Who owns QA?")


def test_is_small_talk_case_insensitive():
    """Test that the check is case insensitive."""
    assert is_small_talk("HOW ARE YOU?")
    assert is_small_talk("CAN EVERYONE HEAR ME?")
