from meeting_notes.ollama_client import OllamaUnavailable, ModelNotFound, OllamaTimeout, OllamaError
from meeting_notes.pipeline import GenerationError


def friendly_error(exc: Exception, installed=None) -> str:
    """Return a user-friendly message for an exception."""
    if isinstance(exc, ModelNotFound):
        suffix = ""
        if installed is not None:
            suffix = f" Installed models: {', '.join(installed)}."
        return exc.args[0] + suffix
    if isinstance(exc, OllamaUnavailable):
        return "The app cannot reach Ollama. Start Ollama on this computer and then generate the notes again."
    if isinstance(exc, OllamaTimeout):
        return "The model did not answer in time. Set a longer timeout in the sidebar or choose a smaller model."
    if isinstance(exc, GenerationError):
        text = str(exc)
        if "Try again" not in text:
            return text + " Try again or choose another model."
        return text
    if isinstance(exc, OllamaError):
        if "memory" in str(exc).lower():
            return "The app cannot use this model because of memory limits. Choose a smaller model that fits in memory."
        return f"The app encountered an error: {exc}. Try again or restart the app if it happens again."
    return f"Something went wrong: {exc}. Try again, or restart the app if it happens again."
