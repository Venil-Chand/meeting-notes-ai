import logging
from meeting_notes.speakers import split_turns
import re
from typing import Callable, List, Optional, Tuple

from meeting_notes.chunking import chunk_turns, format_turns, merge_notes, drop_repeated
from meeting_notes.fake_client import FakeOllamaClient
from meeting_notes.ollama_client import OllamaError
from meeting_notes.models import MeetingNotes, OpenQuestion
from meeting_notes.parsing import parse_notes, answer_schema
from meeting_notes.prompts import build_messages
from meeting_notes.decisions import filter_decisions, undecided_questions, is_unclear
from meeting_notes.quotes import quote_speaker, use_exact_quotes
from meeting_notes.injection import drop_injected_items
from meeting_notes.questions import reconcile_questions
from meeting_notes.models import ActionItem
from meeting_notes.commitments import add_missing_commitments
from meeting_notes.owners import clean_owners
from meeting_notes.deadlines import clean_deadlines, split_deadline
from meeting_notes.reconcile import reconcile_notes
from meeting_notes.quotes import verify_evidence, quote_in_transcript
from meeting_notes.owners import clean_task_text


class GenerationError(Exception):
    """Raised when the model's response could not be parsed into valid notes."""
    pass

log = logging.getLogger('meeting_notes')


def _get_key_words(text: str) -> set[str]:
    """Extract key words from text (4+ letters, lowercase, excluding 'undecided')."""
    if not text:
        return set()
    import re
    words = re.findall(r'\b([a-zA-Z]{4,})\b', text.lower())
    return {w for w in words if w != 'undecided'}


CHUNK_CHARS = 12000


def _generate_one(text: str, client: FakeOllamaClient, model: str, participants=None) -> MeetingNotes:
    system, user = build_messages(text, participants)
    try:
        answer = client.chat_json(model, system, user, schema=answer_schema())
        return parse_notes(answer)
    except ValueError:
        retry_prompt = '\n\nYour previous answer was not valid JSON. Reply with JSON only.'
        answer = client.chat_json(model, system, user + retry_prompt, schema=answer_schema())
        return parse_notes(answer)


def _generate_long(transcript: str, client: FakeOllamaClient, model: str, on_progress: Optional[Callable[[int, int], None]]) -> MeetingNotes:
    from meeting_notes.speakers import split_turns
    participants = list(dict.fromkeys(s for s, _ in split_turns(transcript)))
    lines = [('', line.strip()) for line in transcript.splitlines() if line.strip()]
    chunks = chunk_turns(split_turns(transcript) or lines, 6000, overlap=1)
    parts = []
    failed = []
    for i, chunk in enumerate(chunks, 1):
        try:
            part = _generate_one(format_turns(chunk), client, model, participants)
            if parts:
                part = drop_repeated(part, parts[-1], format_turns(chunk[:1]))
            parts.append(part)
        except (ValueError, GenerationError):
            failed.append(f'Part {i} of {len(chunks)} could not be processed. Decisions and tasks from this part are missing.')
        if on_progress:
            on_progress(i, len(chunks))
    if not parts:
        raise GenerationError('No part of the transcript could be processed. Try again or choose another model.')
    notes = merge_notes(parts)
    notes.warnings.extend(failed)
    if len(parts) > 1:
        try:
            whole = _generate_one(notes.summary, client, model, participants)
            notes.summary = whole.summary or notes.summary
        except (ValueError, OllamaError):
            pass
    return notes


def _has_duplicate_key_words(new_text: str, existing_texts: List[str]) -> bool:
    """Check if new_text shares 2+ key words with any existing text."""
    new_words = _get_key_words(new_text)
    return any(len(new_words & _get_key_words(t)) >= 2 for t in existing_texts)


def generate_notes(transcript: str, client: FakeOllamaClient, model: str, on_progress: Optional[Callable[[int, int], None]] = None) -> MeetingNotes:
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

    log.info('Generating notes for %d characters with %s', len(transcript), model)
    try:
        if len(transcript) > CHUNK_CHARS:
            raw_notes = _generate_long(transcript, client, model, on_progress)
        else:
            raw_notes = _generate_one(transcript, client, model)
        notes = clean_notes(raw_notes, transcript)
        return notes
    except ValueError as e:
        raise GenerationError("The model's answer could not be read as meeting notes. Try again or choose another model.") from e


NOTHING = r"^(?:none|nothing|n/?a|null|tbd|[-.]+)\.?$|^(?:there (?:are|is|were|was) )?no (?:\w+ ){0,2}(?:decisions?|action items?|tasks?|questions?)\b"


def says_nothing(text: str, quote: str, transcript: str) -> bool:
    """Check if text is a placeholder for 'nothing' and the quote is not in the transcript."""
    return bool(re.search(NOTHING, text.strip(), re.IGNORECASE)) and not quote_in_transcript(quote, transcript)


def clean_notes(notes: MeetingNotes, transcript: str) -> MeetingNotes:
    """Clean generated notes by filtering decisions and moving undecided ones to not_decided and open_questions.

    Args:
        notes: The raw MeetingNotes instance.
        transcript: The original transcript (used for context if needed).

    Returns:
        A cleaned copy of the notes with filtered decisions, removed ones in not_decided,
        and undecided proposals added to open_questions.
    """
    notes = use_exact_quotes(notes.model_copy(deep=True), transcript)

    notes.decisions = [d for d in notes.decisions if not says_nothing(d.text, d.quote, transcript)]
    notes.action_items = [a for a in notes.action_items if not says_nothing(a.task, a.quote, transcript)]
    notes.open_questions = [q for q in notes.open_questions if not says_nothing(q.text, q.quote, transcript)]

    kept, removed = filter_decisions(notes.decisions)

    promises = [d for d in removed if re.search(r"\bi(?:'ll| will)\b", d.quote.lower().replace('\u2019', "'"))]

    for d in promises:
        existing_quotes = [a.quote for a in notes.action_items]
        if not any(aq and (aq in d.quote or d.quote in aq) for aq in existing_quotes):
            owner = quote_speaker(d.quote, transcript) or 'Unassigned'
            notes.action_items.append(ActionItem(task=d.text, owner=owner, quote=d.quote))

    removed = [d for d in removed if d not in promises]

    questions = [d for d in notes.decisions if d.text.rstrip().endswith('?')]
    notes.decisions = [d for d in notes.decisions if d not in questions]
    notes.open_questions = notes.open_questions + [OpenQuestion(text=d.text, quote=d.quote) for d in questions]

    notes.decisions = kept
    notes.not_decided += removed

    # Add warnings for decisions with unclear quotes that appear in the transcript
    for d in kept:
        if is_unclear(d) and quote_in_transcript(d.quote, transcript):
            notes.warnings.append(f"Please check this decision, its quote does not clearly confirm it: {d.text}")
    
    # Filter out duplicates before adding undecided questions
    existing_open_texts = [q.text for q in notes.open_questions]
    
    new_undecided = undecided_questions(removed)
    filtered_undecided = []
    for q in new_undecided:
        if not _has_duplicate_key_words(q.text, existing_open_texts):
            filtered_undecided.append(q)
    
    notes.open_questions += filtered_undecided
    
    # Apply commitment finder on every generation
    notes = reconcile_questions(notes, transcript)
    notes = add_missing_commitments(notes, transcript)

    # Clean owners on every generation
    notes = clean_owners(notes, transcript)

    # Clean deadlines on every generation
    notes = clean_deadlines(notes, transcript)

    # Extract deadlines from task text if missing or different
    for item in notes.action_items:
        task, found = split_deadline(item.task)
        if found and (item.deadline == 'Not specified' or item.deadline.lower() == found.lower()):
            item.task = task
            item.deadline = found if item.deadline == 'Not specified' else item.deadline

    # Reconcile changes of plan on every generation (before evidence check)
    notes = reconcile_notes(notes, transcript)

    # Drop injected items before verifying evidence
    notes = drop_injected_items(notes, transcript)

    # Verify evidence on every generation (last step)
    notes = verify_evidence(notes, transcript)

    # Clean task text on every generation
    for item in notes.action_items:
        item.task = clean_task_text(item.task, item.owner)

    # Keep warnings in order and remove duplicates
    notes.warnings = list(dict.fromkeys(notes.warnings))

    return notes
