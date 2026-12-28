import re

NAMES = {
    "january", "february", "march", "april", "may", "june", "july", "august",
    "september", "october", "november", "december",
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"
}


NO_DEADLINE = {
    'none', 'n/a', 'na', 'null', 'tbd', 'tbc', 'unknown', 'unspecified',
    'not specified', 'not mentioned', 'not stated', 'not given', 'not set',
    'no deadline', 'no date', '-', '?'
}


def normalize_deadline(text: str | None) -> str:
    if text is None or not text.strip():
        return "Not specified"

    t = ' '.join(text.split()).rstrip('.')
    t = re.sub(r'^by\s+', '', t, flags=re.I)
    t = re.sub(r'\s*\((?:implied|inferred|assumed|tentative|likely|unclear)\)$', '', t, flags=re.IGNORECASE)

    if t.lower() in NO_DEADLINE or not t:
        return "Not specified"
    
    words = t.split()
    result = []
    for w in words:
        if w.lower() in NAMES:
            result.append(w.capitalize())
        else:
            result.append(w)
    
    return ' '.join(result)


def is_explicit_date(text: str) -> bool:
    MONTHS = r'january|february|march|april|may|june|july|august|september|october|november|december'
    DAY = r'\d{1,2}(st|nd|rd|th)?'
    PATTERNS = [
        r'^' + DAY + r' (' + MONTHS + r')( \d{4})?$',
        r'^(' + MONTHS + ') ' + DAY + r'(, \d{4})?$',
        r'^\d{4}-\d{2}-\d{2}$'
    ]
    return any(re.match(p, text.strip(), re.IGNORECASE) for p in PATTERNS)


def resolve_deadline(deadline: str, transcript: str) -> str:
    if deadline.lower() == "not specified":
        return "Not specified"

    m = re.search(
        re.escape(deadline) + r"(?:, (?:that's|which is|i\.e\.) |\s*\()([^.)]+)",
        transcript,
        re.I
    )
    
    if m and is_explicit_date(m.group(1).strip()):
        return f'{deadline} ({m.group(1).strip()})'
    
    return deadline


def revised_deadline(deadline: str, transcript: str) -> str:
    """Return the new deadline if a 'make it', 'move it to', etc. phrase is found in the turn right after the last mention of the deadline."""
    from meeting_notes.speakers import split_turns
    
    turns = split_turns(transcript)
    if not turns:
        return deadline
    
    # Find the last index whose text contains the deadline (case-insensitive)
    deadline_lower = deadline.lower()
    last_idx = None
    for i, (speaker, text) in enumerate(turns):
        if deadline_lower in text.lower():
            last_idx = i
    
    if last_idx is None:
        return deadline
    
    next_idx = last_idx + 1
    if next_idx >= len(turns):
        return deadline
    
    next_speaker, next_text = turns[next_idx]
    
    # Search for the pattern in the next turn's text
    m = re.search(
        r'(?:make it|move it to|push it to|change it to)\s+(.+?)(?:\s+instead|\s+please|[,.?!]|$)',
        next_text,
        re.I
    )
    
    if not m:
        return deadline
    
    candidate = m.group(1).strip()
    
    # Check if the candidate looks like a time (digit, weekday, month, or word such as tomorrow, week, noon)
    time_pattern = r'\d|\b(today|tonight|tomorrow|noon|morning|afternoon|evening|week|weekend|month|quarter|year|(mon|tues|wednes|thurs|fri|satur|sun)day|january|february|march|april|may|june|july|august|september|october|november|december)\b'
    
    if re.search(time_pattern, candidate, re.I):
        return candidate
    
    return deadline


def clean_deadlines(notes, transcript) -> "meeting_notes.models.MeetingNotes":
    import meeting_notes.models as models
    notes = notes.model_copy(deep=True)
    for item in notes.action_items:
        d = normalize_deadline(item.deadline)
        r = revised_deadline(d, transcript)
        res = resolve_deadline(r, transcript)
        item.deadline = res
    return notes
