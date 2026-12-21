from meeting_notes.prompts import build_messages
from meeting_notes.parsing import parse_notes


class GenerationError(Exception):
    """Raised when the model's answer could not be parsed as valid meeting notes."""


def generate_notes(transcript: str, client, model: str) -> "MeetingNotes":
    """Generate validated notes from a transcript.

    Args:
        transcript: The raw meeting transcript text.
        client: An OllamaClient or FakeOllamaClient instance.
        model: The model name to use.

    Returns:
        A MeetingNotes object.
    """
    system, user = build_messages(transcript)
    answer = client.chat_json(model, system, user)
    try:
        return parse_notes(answer)
    except ValueError as e:
        raise GenerationError("The model's answer could not be read as meeting notes. Try again or choose another model.") from e
