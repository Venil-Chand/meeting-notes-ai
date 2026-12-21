from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.models import MeetingNotes
from meeting_notes.parsing import parse_notes
from meeting_notes.prompts import build_messages


class GenerationError(Exception):
    """Raised when the model's answer could not be parsed into valid notes."""

    pass


def generate_notes(transcript: str, client: FakeOllamaClient, model: str) -> MeetingNotes:
    """Generate validated notes from a transcript using the provided client and model.

    Args:
        transcript: The meeting transcript text.
        client: A client instance with a chat_json method (e.g., FakeOllamaClient).
        model: The model name to use for generation.

    Returns:
        A validated MeetingNotes instance.

    Raises:
        GenerationError: If the model's answer could not be parsed into valid notes.
    """
    system, user = build_messages(transcript)
    answer = client.chat_json(model, system, user)
    try:
        return parse_notes(answer)
    except ValueError as e:
        raise GenerationError("The model's answer could not be read as meeting notes. Try again or choose another model.") from e
