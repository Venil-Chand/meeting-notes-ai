PREFERRED_FAMILIES = ('gemma4', 'qwen3.5', 'qwen2.5', 'llama3', 'mistral')


def choose_model(installed: list[str], preferred: str | None = None) -> str | None:
    """Select a model based on preference or installed models.

    Args:
        installed: List of installed model names (e.g., "gemma4:e4b").
        preferred: Optional specific model name to use if installed.

    Returns:
        The selected model name, or None if no models are installed.
    """
    if preferred and preferred in installed:
        return preferred

    for family in PREFERRED_FAMILIES:
        for name in installed:
            if name.startswith(family):
                return name

    if installed:
        return installed[0]

    return None


def no_models_message() -> str:
    """Return a message instructing the user to pull a model when none are installed."""
    return 'No models are installed. Open a terminal and run: ollama pull gemma4:e4b'
