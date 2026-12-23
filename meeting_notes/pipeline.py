import logging
from meeting_notes.summary_checks import split_sentences
import re
from typing import Any

from meeting_notes.prompts import build_messages
from meeting_notes.parsing import parse_notes, answer_schema
from meeting_notes.models import MeetingNotes
from meeting_notes.decisions import filter_decisions, undecided_questions, is_unclear
from meeting_notes.models import OpenQuestion
from meeting_notes.commitments import add_missing_commitments
from meeting_notes.owners import clean_owners
from meeting_notes.deadlines import clean_deadlines, split_deadline
from meeting_notes.quotes import verify_evidence, use_exact_quotes
from meeting_notes.questions import reconcile_questions
from meeting_notes.reconcile import reconcile_notes
from meeting_notes.speakers import split_turns
from meeting_notes.chunking import chunk_turns, format_turns, merge_notes
from meeting_notes.injection import drop_injected_items
PLACEHOLDERS = {'n/a', 'none', '-', 'tbd', 'nothing', 'no action items'}
from meeting_notes.owners import clean_task_text


CHUNK_CHARS = 12000
MAX_CHUNKS = 20

log = logging.getLogger('meeting_notes')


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
    notes = use_exact_quotes(notes, transcript)
    notes = notes.model_copy(deep=True)
    notes.summary = ' '.join(split_sentences(notes.summary)[:5])
    notes.action_items = [a for a in notes.action_items if a.task.strip().lower() not in PLACEHOLDERS]

    # Move decisions ending with '?' to open_questions before filtering
    questions = [d for d in notes.decisions if d.text.rstrip().endswith('?')]
    notes.decisions = [d for d in notes.decisions if d not in questions]
    notes.open_questions = notes.open_questions + [OpenQuestion(text=d.text, quote=d.quote) for d in questions]

    kept, removed = filter_decisions(notes.decisions)
    notes.decisions = kept
    notes.not_decided += removed
    
    # Add warnings for decisions kept because they are unclear
    for d in kept:
        if is_unclear(d):
            notes.warnings.append(f'Please check this decision, its quote does not clearly confirm it: {d.text}')
    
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

    for item in notes.action_items:
        item.task = clean_task_text(item.task, item.owner)

    # Move deadlines out of task text if missing or different
    for item in notes.action_items:
        task, found = split_deadline(item.task)
        if found and (item.deadline == 'Not specified' or item.deadline.lower() == found.lower()):
            item.task = task
            item.deadline = found if item.deadline == 'Not specified' else item.deadline

    return notes


def _generate_one(text: str, participants: list[str], client, model: str) -> MeetingNotes:
    """Generate notes for a single chunk of text."""
    system, user = build_messages(text, participants=participants)
    try:
        answer = client.chat_json(model, system, user, schema=answer_schema())
        return parse_notes(answer)
    except ValueError:
        user += '\n\nYour previous answer was not valid JSON. Reply with JSON only.'
        answer = client.chat_json(model, system, user, schema=answer_schema())
        return parse_notes(answer)


def generate_notes(transcript: str, client, model: str, on_progress=None) -> MeetingNotes:
    """Generate validated notes from a transcript using the given client and model.

    Calls client.chat_json with system and user messages built from the transcript,
    then parses the answer into a MeetingNotes object, then cleans it.
    For long transcripts, splits into chunks and merges results.
    """
    if not transcript.strip():
        raise GenerationError("The transcript is empty.")
    
    log.info('Generating notes for %d characters with %s', len(transcript), model)
    
    # Extract participants (speakers in order of appearance)
    turns = split_turns(transcript)
    participants = list(dict.fromkeys(s for s, _ in turns))
    
    system, user = build_messages(transcript, participants=participants)
    
    try:
        if len(transcript) <= CHUNK_CHARS:
            notes = _generate_one(transcript, participants, client, model)
        else:
            lines = [('', line.strip()) for line in transcript.splitlines() if line.strip()]
            chunks = chunk_turns(split_turns(transcript) or lines, 6000, overlap=1)
            if len(chunks) > MAX_CHUNKS:
                raise GenerationError('This transcript is too long to process on this computer.')
            
            parts = []
            failed = []
            for i, chunk in enumerate(chunks, 1):
                try:
                    part = _generate_one(format_turns(chunk), participants, client, model)
                    parts.append(part)
                except (ValueError, GenerationError) as e:
                    failed.append(f'Part {i} of {len(chunks)} could not be processed: {e}')
                
                if on_progress:
                    on_progress(i, len(chunks))
            
            if not parts:
                raise GenerationError('No part of the transcript could be processed. Try again or choose another model.')
            
            notes = merge_notes(parts)
            notes.warnings.extend(failed)
        
        notes = clean_notes(notes, transcript)
        notes = drop_injected_items(notes, transcript)
        notes = reconcile_questions(notes, transcript)
        notes = reconcile_notes(notes, transcript)
        notes = verify_evidence(notes, transcript)
        notes = clean_deadlines(notes, transcript)
        notes = clean_owners(notes, transcript)
        return notes
    except ValueError as e:
        raise GenerationError("The model's answer could not be read as meeting notes. Try again or choose another model.") from e
