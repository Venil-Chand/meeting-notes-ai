import re
import difflib


def strip_speaker_label(quote: str) -> str:
    """Remove a leading speaker label like 'Name:' from the start of a quote.

    Args:
        quote: The quoted text which may start with a speaker label.

    Returns:
        The quote with any leading speaker label removed.
    """
    return re.sub(r'^\s*[A-Z][\w .\'-]{0,40}:\s*', '', quote, count=1)


def normalize_for_match(text: str) -> str:
    """Normalize text for matching quotes.
    
    Converts curly quotes to straight ones, en and em dashes to '-', 
    collapses whitespace runs into one space, then strips and lower-cases.
    """
    if not isinstance(text, str):
        return ""
    
    translator = {
        0x2018: "'",
        0x2019: "'",
        0x201c: '"',
        0x201d: '"',
        0x2013: '-',
        0x2014: '-'
    }
    
    normalized = text.translate(translator)
    normalized = ' '.join(normalized.split())
    return normalized.lower()


def quote_in_transcript(quote: str, transcript: str) -> bool:
    """Check if a quote appears in the transcript.

    Normalizes both texts for comparison, strips surrounding quote marks
    and trailing punctuation from the quote, then checks substring match.
    Handles ellipsis ('...' or '…') by ensuring all parts appear in order.
    Strips speaker labels from the quote before matching.
    """
    q = strip_speaker_label(quote)
    q = normalize_for_match(q).strip('"\'').rstrip('.,!? ')

    if not q:
        return False

    # Split on ellipsis (three dots or single character ellipsis)
    parts = [p for p in re.split(r'\.\.\.|…', q) if p.strip()]

    if not parts:
        return False

    text = normalize_for_match(transcript)
    pos = 0

    for part in parts:
        # Find the next occurrence of this part starting from current position
        idx = text.find(part, pos)
        if idx == -1:
            return False
        pos = idx + len(part)

    return True


def quote_line(quote: str, transcript: str) -> int | None:
    """Find the 0-based index of the first line containing the normalized quote.
    
    Args:
        quote: The text to search for in the transcript.
        transcript: The full meeting transcript as a string with newlines.
        
    Returns:
        The 0-based index of the first line containing the quote, or None if not found.
    """
    q = normalize_for_match(quote).rstrip('.,!? ')
    
    if not q:
        return None
    
    lines = [normalize_for_match(l) for l in transcript.splitlines()]
    
    for i, line in enumerate(lines):
        if q in line:
            return i
    
    return None


def count_occurrences(quote: str, transcript: str) -> int:
    """Count how many lines contain the normalized quote.
    
    Args:
        quote: The text to search for in the transcript.
        transcript: The full meeting transcript as a string with newlines.
        
    Returns:
        The number of lines containing the quote.
    """
    q = normalize_for_match(quote).rstrip('.,!? ')
    
    if not q:
        return 0
    
    lines = [normalize_for_match(l) for l in transcript.splitlines()]
    
    return sum(1 for line in lines if q in line)


def quote_speaker(quote: str, transcript: str) -> str | None:
    """Find the speaker of a quote.
    
    Returns the speaker of the first turn whose normalised text contains 
    the normalised quote, or None if not found.
    
    Args:
        quote: The quoted text to search for.
        transcript: The full meeting transcript.
        
    Returns:
        The speaker name as a string, or None if the quote is not found.
    """
    q = normalize_for_match(quote).rstrip('.,!? ')
    
    if not q:
        return None
    
    for speaker, text in split_turns(transcript):
        t = normalize_for_match(text)
        if q in t:
            return speaker
    
    return None


def split_turns(text: str) -> list[tuple[str, str]]:
    """Split a transcript into (speaker, text) tuples.
    
    Args:
        text: The transcript text to split.
        
    Returns:
        A list of (speaker, text) tuples for each non-empty line that has 'Name:' before its first colon.
        Both parts are stripped. Returns an empty list for empty text.
    """
    if not text.strip():
        return []
    
    result = []
    current_speaker = None
    current_text = None
    
    for line in text.splitlines():
        if not line.strip():
            continue
        
        if ':' not in line:
            if current_speaker is not None:
                current_text += ' ' + line.strip()
            continue
        
        speaker, sep, rest = line.partition(':')
        
        if sep and speaker.strip():
            if current_speaker is not None:
                result.append((current_speaker, current_text))
            
            current_speaker = clean_speaker(speaker.strip())
            current_text = rest.strip()
    
    if current_speaker is not None:
        result.append((current_speaker, current_text))
        
    return result


def clean_speaker(label: str) -> str:
    """Clean a speaker label by removing roles and normalising case.
    
    Args:
        label: The raw speaker label (e.g., "ALEX", "Priya (Finance)", "  Dr. Lee ").
        
    Returns:
        A cleaned label with trailing role removed, stripped of whitespace, 
        and all-caps names converted to title case. Mixed-case names are left unchanged.
    """
    # Remove trailing role in parentheses
    label = re.sub(r'\s*\(.*?\)\s*$', '', label).strip()
    
    # Convert all-caps to title case
    if label.isupper():
        label = label.title()
        
    return label


def verify_evidence(notes, transcript: str) -> 'meeting_notes.models.MeetingNotes':
    """Verify that decisions and action items have supporting quotes in the transcript.
    
    Removes decisions whose quote is missing or not found from the transcript.
    Flags action items with missing or unfound quotes but keeps them in the list.
    Also checks open questions: a quote that is not empty and not found in the 
    transcript is replaced by '' and a warning is added. Questions without a 
    quote give no warning.
    
    Args:
        notes: The MeetingNotes object to verify.
        transcript: The meeting transcript text.
        
    Returns:
        A new MeetingNotes object with unsupported decisions removed and warnings added.
    """
    from meeting_notes.models import MeetingNotes, Decision, ActionItem
    
    # Deep copy the notes to avoid mutating the original
    notes = notes.model_copy(deep=True)
    
    warnings = []
    kept_decisions = []
    
    # Check each decision for supporting quote
    for decision in notes.decisions:
        if not quote_in_transcript(decision.quote, transcript):
            warning = f"Removed a decision with no support in the transcript: {decision.text}"
            warnings.append(warning)
        else:
            kept_decisions.append(decision)
    
    # Check each action item for supporting quote
    for action_item in notes.action_items:
        if not action_item.quote or not quote_in_transcript(action_item.quote, transcript):
            if not action_item.quote:
                warning = f"No supporting quote for action item: {action_item.task}"
            else:
                warning = f"Quote not found in the transcript for action item: {action_item.task}"
            warnings.append(warning)
        elif len(action_item.quote.split()) < 3:
            warning = f'Quote too short to support action item: {action_item.task}'
            warnings.append(warning)
    
    # Check each open question for supporting quote
    for question in notes.open_questions:
        if question.quote and not quote_in_transcript(question.quote, transcript):
            warning = f"Quote not found in the transcript for open question: {question.text}"
            warnings.append(warning)
            question.quote = ''
    
    # Add warnings to the notes object
    notes.warnings.extend(warnings)
    
    # Replace decisions with kept ones
    notes.decisions = kept_decisions
    
    return notes


def repair_quote(quote: str, transcript: str) -> str | None:
    """Find the most similar transcript sentence that matches at least 90%.
    
    Splits each turn's text into sentences and scores them using difflib.
    Returns the original transcript sentence (with speaker labels removed) 
    if similarity is >= 0.9, otherwise returns None.
    
    Args:
        quote: The quoted text to search for.
        transcript: The full meeting transcript.
        
    Returns:
        The most similar transcript sentence if ratio >= 0.9, else None.
    """
    # Split transcript into turns (speaker, text)
    turns = split_turns(transcript)
    
    best_match = None
    best_ratio = 0.0
    
    for speaker, turn_text in turns:
        # Remove speaker label and normalize
        clean_text = turn_text.strip()
        
        # Split into sentences (simple heuristic: period followed by space or end of string)
        # Also handle abbreviations like "Mr." by keeping them as potential sentence ends
        # But for simplicity, we split on . ! ? followed by whitespace or end
        
        # Use a regex to split on sentence-ending punctuation that is not part of an abbreviation
        # For now, simple split on . ! ? 
        sentences = re.split(r'(?<=[.!?])\s+', clean_text)
        
        for s in sentences:
            s = s.strip()
            if not s:
                continue
            
            # Normalize both texts for comparison
            q_norm = normalize_for_match(quote)
            s_norm = normalize_for_match(s)
            
            # Calculate similarity ratio
            ratio = difflib.SequenceMatcher(None, q_norm, s_norm).ratio()
            
            if ratio >= 0.9 and ratio > best_ratio:
                best_ratio = ratio
                best_match = s
    
    return best_match


def use_exact_quotes(notes, transcript: str) -> 'meeting_notes.models.MeetingNotes':
    """Replace quotes not found in the transcript with repaired versions.
    
    For every item in decisions, action_items and open_questions that has a quote 
    which quote_in_transcript does not find, set item.quote to the repaired sentence 
    if there is one.
    
    Args:
        notes: The MeetingNotes object to process.
        transcript: The meeting transcript text.
        
    Returns:
        A new MeetingNotes object with quotes replaced where possible.
    """
    from meeting_notes.models import MeetingNotes
    
    # Deep copy the notes to avoid mutating the original
    notes = notes.model_copy(deep=True)
    
    # Check each decision for supporting quote and repair if needed
    for decision in notes.decisions:
        if not quote_in_transcript(decision.quote, transcript):
            repaired = repair_quote(decision.quote, transcript)
            if repaired is not None:
                decision.quote = repaired
    
    # Check each action item for supporting quote and repair if needed
    for action_item in notes.action_items:
        if not action_item.quote or not quote_in_transcript(action_item.quote, transcript):
            if not action_item.quote:
                continue
            repaired = repair_quote(action_item.quote, transcript)
            if repaired is not None:
                action_item.quote = repaired
    
    # Check each open question for supporting quote and repair if needed
    for open_question in notes.open_questions:
        if not quote_in_transcript(open_question.quote, transcript):
            repaired = repair_quote(open_question.quote, transcript)
            if repaired is not None:
                open_question.quote = repaired
    
    return notes
