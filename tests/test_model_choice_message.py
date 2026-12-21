from meeting_notes.model_choice import no_models_message


def test_no_models_message_contains_pull_command():
    """Check that the message contains the expected pull command."""
    assert "ollama pull gemma4:e4b" in no_models_message()


def test_no_models_message_is_constant_string():
    """Ensure the function returns a constant string without side effects."""
    msg1 = no_models_message()
    msg2 = no_models_message()
    assert msg1 == msg2


def test_no_models_message_starts_with_expected_text():
    """Verify the message starts with the expected prefix."""
    msg = no_models_message()
    assert msg.startswith("No models are installed. Open a terminal and run: ")
