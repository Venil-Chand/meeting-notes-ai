from meeting_notes.model_choice import no_models_message


def test_no_models_message_contains_pull_command():
    message = no_models_message()
    assert 'ollama pull gemma4:e4b' in message


def test_no_models_message_starts_with_instruction():
    message = no_models_message()
    assert message.startswith('No models are installed.')


def test_no_models_message_mentions_terminal():
    message = no_models_message()
    assert 'terminal' in message
