import re
from typing import Any

from meeting_notes.prompts import build_messages
from meeting_notes.parsing import parse_notes
from meeting_notes.models import MeetingNotes
from meeting_notes.decisions import filter_decisions, undecided_questions
from meeting_notes.commitments import add_missing_commitments
from meeting_notes.owners import clean_owners
from meeting_notes.deadlines import clean_deadlines
from meeting_notes.quotes import verify_evidence
from meeting_notes.questions import reconcile_questions
from meeting_notes.reconcile import reconcile_notes


class GenerationError(Exception):
    """Raised when the model's answer could not be parsed into notes."""
    pass


def clean_notes(notes: MeetingNotes, transcript: str) -> MeetingNotes:
    """Clean notes by filtering decisions and moving undecided ones to not_decided.

    Returns a deep copy of notes with:
      - decisions filtered to only confirmed decisions
      - removed decisions added to not_decided
      - undecided proposals from removed decisions added to open_questions,
        but only if no existing open question shares two or more key words (4+ letters)
        with the new one.
    """
    notes = notes.model_copy(deep=True)
    kept, removed = filter_decisions(notes.decisions)
    notes.decisions = kept
    notes.not_decided += removed
    
    # Extract undecided questions from removed decisions
    raw_undecided = undecided_questions(removed)
    
    # Filter out duplicates based on shared key words (4+ letters)
    existing_words = {w for w in re.findall(r'[a-z]+', notes.open_questions[0].text.lower()) if len(w) >= 4} if notes.open_questions else set()
    
    filtered_undecided = []
    for q in raw_undecided:
        q_words = {w for w in re.findall(r'[a-z]+', q.text.lower()) if len(w) >= 4 and w != 'undecided'}
        # Skip if any existing open question shares 2+ key words
        if not any(len(q_words & {w for w in re.findall(r'[a-z]+', o.text.lower()) if len(w) >= 4}) >= 2 for o in notes.open_questions):
            filtered_undecided.append(q)
    
    notes.open_questions += filtered_undecided
    
    # Add missing commitments using rule-based detection
    notes = add_missing_commitments(notes, transcript)
    
    return notes


def generate_notes(transcript: str, client, model: str) -> object:
    """Generate validated notes from a transcript using the given client and model.

    Calls client.chat_json with system and user messages built from the transcript,
    then parses the answer into a MeetingNotes object, then cleans it.
    """
    if not transcript.strip():
        raise GenerationError("The transcript is empty.")
    
    system, user = build_messages(transcript)
    answer = client.chat_json(model, system, user, schema=MeetingNotes.model_json_schema())
    try:
        notes = parse_notes(answer)
        notes = clean_notes(notes, transcript)
        notes = reconcile_questions(notes, transcript)
        notes = reconcile_notes(notes, transcript)
        notes = verify_evidence(notes, transcript)
        notes = clean_deadlines(notes, transcript)
        notes = clean_owners(notes, transcript)
        return notes
    except ValueError as e:
        raise GenerationError("The model's answer could not be read as meeting notes. Try again or choose another model.") from e
