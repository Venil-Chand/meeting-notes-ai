from meeting_notes.ollama_client import OllamaUnavailable, ModelNotFound, OllamaTimeout
from meeting_notes.pipeline import GenerationError


def friendly_error(exc: Exception, installed=None) -> str:
    """Return a user-friendly error message with a next step for the given exception."""
    if 'memory' in str(exc).lower():
        return "This model needs more memory than this computer has free. Close other programs or choose a smaller model."

    if isinstance(exc, ModelNotFound):
        msg = str(exc)
        if installed:
            msg += f". Installed models: {', '.join(installed)}."
        return msg

    if isinstance(exc, OllamaUnavailable):
        return "The app cannot reach Ollama. Start Ollama on this computer and then generate the notes again."

    if isinstance(exc, OllamaTimeout):
        return "The model did not answer in time. Set a longer timeout in the sidebar or choose a smaller model."

    if isinstance(exc, GenerationError):
        text = str(exc)
        return text if "Try again" in text else text + " Try again or choose another model."

    return f"Something went wrong: {exc}. Try again, or restart the app if it happens again."
