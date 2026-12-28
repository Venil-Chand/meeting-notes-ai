import re
from typing import List, Tuple

from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.models import MeetingNotes
from meeting_notes.parsing import parse_notes, answer_schema
from meeting_notes.prompts import build_messages
from meeting_notes.decisions import filter_decisions, undecided_questions
from meeting_notes.commitments import add_missing_commitments
from meeting_notes.owners import clean_owners
from meeting_notes.deadlines import clean_deadlines


class GenerationError(Exception):
    """Raised when the model's response could not be parsed into valid notes."""
    pass


def _get_key_words(text: str) -> set[str]:
    """Extract key words from text (4+ letters, lowercase, excluding 'undecided')."""
    return {w for w in re.findall(r'[a-z]+', text.lower()) if len(w) >= 4 and w != 'undecided'}


def _has_duplicate_key_words(new_text: str, existing_texts: List[str]) -> bool:
    """Check if new_text shares 2+ key words with any existing text."""
    new_words = _get_key_words(new_text)
    return any(len(new_words & _get_key_words(t)) >= 2 for t in existing_texts)


def generate_notes(transcript: str, client: FakeOllamaClient, model: str) -> MeetingNotes:
    """Generate validated notes from a transcript using the provided client and model.

    Args:
        transcript: The raw meeting transcript text.
        client: A client object with a chat_json method (e.g., FakeOllamaClient).
        model: The model name to use for the request.

    Returns:
        A validated MeetingNotes instance.

    Raises:
        GenerationError: If the transcript is empty or if the model's response could not be parsed into valid notes.
    """
    if not transcript.strip():
        raise GenerationError("The transcript is empty.")
    
    system, user = build_messages(transcript)
    answer = client.chat_json(model, system, user, schema=answer_schema())
    try:
        raw_notes = parse_notes(answer)
        notes = clean_notes(raw_notes, transcript)
        return notes
    except ValueError as e:
        raise GenerationError("The model's answer could not be read as meeting notes. Try again or choose another model.") from e


def clean_notes(notes: MeetingNotes, transcript: str) -> MeetingNotes:
    """Clean generated notes by filtering decisions and moving undecided ones to not_decided and open_questions.

    Args:
        notes: The raw MeetingNotes instance.
        transcript: The original transcript (used for context if needed).

    Returns:
        A cleaned copy of the notes with filtered decisions, removed ones in not_decided,
        and undecided proposals added to open_questions.
    """
    notes = notes.model_copy(deep=True)
    kept, removed = filter_decisions(notes.decisions)
    notes.decisions = kept
    notes.not_decided += removed
    
    # Filter out duplicates before adding undecided questions
    existing_open_texts = [q.text for q in notes.open_questions]
    
    new_undecided = undecided_questions(removed)
    filtered_undecided = []
    for q in new_undecided:
        if not _has_duplicate_key_words(q.text, existing_open_texts):
            filtered_undecided.append(q)
    
    notes.open_questions += filtered_undecided
    
    # Apply commitment finder on every generation
    notes = add_missing_commitments(notes, transcript)
    
    # Clean owners on every generation
    notes = clean_owners(notes, transcript)
    
    # Clean deadlines on every generation
    notes = clean_deadlines(notes, transcript)
    
    return notes
