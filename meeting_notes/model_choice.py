PREFERRED_FAMILIES = ('gemma4', 'qwen3.5', 'qwen2.5', 'llama3', 'mistral')


def no_models_message() -> str:
    return 'No models are installed. Open a terminal and run: ollama pull gemma4:e4b'


def choose_model(installed: list[str], preferred: str | None = None) -> str | None:
    if preferred and any(name.startswith(preferred.split(':')[0]) for name in installed):
        return preferred

    for family in PREFERRED_FAMILIES:
        for name in installed:
            if name.startswith(family):
                return name

    if installed:
        return installed[0]

    return None
