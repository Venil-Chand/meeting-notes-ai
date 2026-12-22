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
        return "Start Ollama"
    if isinstance(exc, OllamaTimeout):
        return "longer timeout or smaller model"
    if str(exc).lower().find("memory") != -1:
        return "Try a smaller model to fit in memory"
    if isinstance(exc, GenerationError):
        return "Try again"
    return f"Something went wrong: {exc}"
