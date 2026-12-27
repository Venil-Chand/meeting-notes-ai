from meeting_notes.model_choice import no_models_message


def test_no_models_message_contains_pull_command():
    """Test that the message contains the expected pull command."""
    message = no_models_message()
    assert "ollama pull gemma4:e4b" in message


def test_no_models_message_content():
    """Test that the message has the expected content."""
    message = no_models_message()
    assert message.startswith("No models are installed. Open a terminal and run:")
