from meeting_notes.questions import is_small_talk


def test_new_small_talk_phrases():
    """Test that the new small-talk phrases are recognized."""
    for q in ("Any updates?", "Shall we wrap up?", "Anything else?", "Is that everything?"):
        assert is_small_talk(q), f"Failed to recognize '{q}' as small talk"


def test_new_small_talk_phrases_case_insensitive():
    """Test that the new small-talk phrases are case-insensitive."""
    for q in ("any updates?", "SHALL WE WRAP UP?", "anything else", "IS THAT EVERYTHING?"):
        assert is_small_talk(q), f"Failed to recognize '{q}' as small talk (case insensitive)"


def test_non_small_talk_question():
    """Test that a non-small-talk question is not recognized as such."""
    assert not is_small_talk("Who signs the contract?")
