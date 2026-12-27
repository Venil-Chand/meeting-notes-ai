import re
from meeting_notes.speakers import split_turns
import difflib
from typing import Optional

def normalize_for_match(text: str) -> str:
    """Normalize text for quote matching by converting curly quotes/dashes to straight ones,
    collapsing whitespace, and lower-casing."""
    if not isinstance(text, str):
        return ""

    translator = {
        0x2018: "'",  # Left single quotation mark
        0x2019: "'",  # Right single quotation mark
        0x201c: '"',  # Left double quotation mark
        0x201d: '"',  # Right double quotation mark
        0x2013: '-',  # En dash
        0x2014: '-',  # Em dash
    }

    normalized = text.translate(translator)
    normalized = ' '.join(normalized.split())
    return normalized.lower()


def quote_in_transcript(quote: str, transcript: str) -> bool:
    """Check if a quote appears in the transcript.
    
    Normalizes both texts, strips surrounding quotes and trailing punctuation from the quote,
    then checks if the cleaned quote is a substring of the normalized transcript.
    Returns False for empty quotes.
    Matches '...' or '…' when every part appears in order.
    """
    q = normalize_for_match(quote).strip('"\'').rstrip('.,!? ')
    if not q:
        return False
    
    t = normalize_for_match(transcript)
    
    # Split quote by ellipsis (both standard and unicode) to handle shortened quotes
    parts = [p for p in re.split(r'\.\.\.|…', q) if p.strip()]
    
    pos = 0
    for part in parts:
        pos = t.find(part, pos)
        if pos == -1:
            return False
        pos += len(part)
    
    return True


def repair_quote(quote: str, transcript: str) -> Optional[str]:
    """Return the most similar transcript sentence (speaker labels removed) when difflib similarity is at least 0.9, else None."""
    from meeting_notes.speakers import split_turns

    sentences = []
    for speaker, text in split_turns(transcript):
        sentences.extend(re.split(r'(?<=[.!?])\s+', text.strip()))

    best_ratio = 0.0
    best_sentence = None

    for sentence in sentences:
        ratio = difflib.SequenceMatcher(None, normalize_for_match(quote), normalize_for_match(sentence)).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_sentence = sentence

    return best_sentence if best_ratio >= 0.9 else None


def quote_speaker(quote: str, transcript: str) -> Optional[str]:
    """Return the speaker of the first turn whose normalized text contains the normalized quote.
    
    Args:
        quote: The text to search for.
        transcript: The full meeting transcript.
        
    Returns:
        The name of the speaker who said the quote, or None if not found.
    """
    from meeting_notes.speakers import split_turns
    
    normalized_quote = normalize_for_match(quote).rstrip('.,!? ')
    
    for speaker, text in split_turns(transcript):
        if normalized_quote in normalize_for_match(text):
            return speaker
            
    return None



from meeting_notes.labels import clean_line


def without_speaker(quote: str, transcript: str) -> str:
    """Remove speaker name and time from the start of a quote if found in the transcript."""
    line = clean_line(quote)
    for speaker, _ in split_turns(transcript):
        if speaker and line.startswith(speaker + ':'):
            return line[len(speaker) + 1:].strip().strip('"').strip()
    return quote


def use_exact_quotes(notes, transcript: str) -> "MeetingNotes":
    """Replace quotes not found in the transcript with repaired sentences from repair_quote."""
    notes = notes.model_copy(deep=True)

    for entry in [*notes.decisions, *notes.action_items, *notes.open_questions]:
        entry.quote = without_speaker(entry.quote, transcript)
        if not quote_in_transcript(entry.quote, transcript):
            repaired = repair_quote(entry.quote, transcript)
            if repaired:
                entry.quote = repaired

    return notes


def verify_evidence(notes, transcript: str) -> "MeetingNotes":
    """Verify that decisions and action items have supporting quotes in the transcript.
    
    Removes decisions without support and flags action items with missing or unfound quotes.
    Returns a deep copy of the notes with updated lists and appended warnings.
    """
    from meeting_notes.models import MeetingNotes, Decision, ActionItem
    
    notes = notes.model_copy(deep=True)
    
    # Process decisions: keep only those with supporting quotes
    kept_decisions = []
    for decision in notes.decisions:
        if quote_in_transcript(decision.quote, transcript):
            kept_decisions.append(decision)
        else:
            notes.warnings.append(f"Removed a decision with no support in the transcript: {decision.text}")
    
    notes.decisions = kept_decisions
    
    # Process action items: always keep them but flag missing quotes
    for item in notes.action_items:
        task_text = item.task

        if not item.quote.strip():
            notes.warnings.append(f"No supporting quote for action item: {task_text}")
        elif not quote_in_transcript(item.quote, transcript):
            notes.warnings.append(f"Quote not found in the transcript for action item: {task_text}")
        elif item.quote and len(item.quote.split()) < 3:
            notes.warnings.append(f"Quote too short to support action item: {task_text}")

    # Process open questions: flag missing quotes but keep the question
    for question in notes.open_questions:
        if question.quote and not quote_in_transcript(question.quote, transcript):
            notes.warnings.append(f"Quote not found in the transcript for open question: {question.text}")
            question.quote = ''

    return notes
