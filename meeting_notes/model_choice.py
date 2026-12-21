PREFERRED_FAMILIES = ('gemma4', 'qwen3.5', 'qwen2.5', 'llama3', 'mistral')


def choose_model(installed: list[str], preferred: str | None = None) -> str | None:
    """
    Select a model based on installed models and user preference.

    Returns the first installed model whose name starts with a preferred family,
    in family order; else the first installed model; None if nothing is installed.

    If a specific model string is explicitly requested (preferred), it returns that exact string
    if found in installed list, otherwise falls back to the family matching logic or first installed.
    """
    # If a specific model is requested (preferred), check if it's installed
    if preferred:
        if preferred in installed:
            return preferred

    # Loop over families, then over installed names, and return the first name.startswith(family)
    for family in PREFERRED_FAMILIES:
        for name in installed:
            if name.startswith(family):
                return name

    # If nothing matches a preferred family, return the first installed model
    if installed:
        return installed[0]

    return None


def no_models_message() -> str:
    """Return a message suggesting to pull gemma4:e4b when no models are installed."""
    return 'No models are installed. Open a terminal and run: ollama pull gemma4:e4b'
