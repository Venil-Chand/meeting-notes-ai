from meeting_notes.prompts import build_messages
from meeting_notes.parsing import parse_notes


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
    return parse_notes(answer)
