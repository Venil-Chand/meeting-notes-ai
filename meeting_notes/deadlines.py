import re

NAMES = {
    "january", "february", "march", "april", "may", "june", "july", "august",
    "september", "october", "november", "december",
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"
}


def normalize_deadline(text: str | None) -> str:
    """Normalize a deadline string to a clean relative date or 'Not specified'."""
    if text is None or not text.strip():
        return "Not specified"

    t = ' '.join(text.split()).rstrip('.')
    t = re.sub(r'^by\s+', '', t, flags=re.I)
    
    words = t.split()
    normalized_words = [w.capitalize() if w.lower() in NAMES else w for w in words]
    
    return ' '.join(normalized_words)


def is_explicit_date(text: str) -> bool:
    """Check if text is an explicit calendar date."""
    MONTHS = r'january|february|march|april|may|june|july|august|september|october|november|december'
    DAY = r'\d{1,2}(st|nd|rd|th)?'
    
    PATTERNS = [
        r'^' + DAY + r' (' + MONTHS + r')( \d{4})?$',
        r'^(' + MONTHS + ') ' + DAY + r'(, \d{4})?$',
        r'^\d{4}-\d{2}-\d{2}$'
    ]
    
    return any(re.match(p, text.strip(), re.IGNORECASE) for p in PATTERNS)


def resolve_deadline(deadline: str, transcript: str) -> str:
    """Resolve a deadline with an explicit date found in the transcript."""
    if normalize_deadline(deadline) == "Not specified":
        return deadline

    m = re.search(re.escape(deadline) + r"(?:, (?:that's|which is|i\.e\.) |\s*\()([^.)]+)", transcript, re.I)
    
    if m and is_explicit_date(m.group(1).strip()):
        return f'{deadline} ({m.group(1).strip()})'
    
    return deadline


def revised_deadline(deadline: str, transcript: str) -> str:
    """Return the new deadline if found in the turn after the last mention of the old one."""
    from meeting_notes.speakers import split_turns
    
    turns = split_turns(transcript)
    
    # Find the last index whose text contains the deadline (case-insensitive)
    last_idx = -1
    for i, (speaker, text) in enumerate(turns):
        if deadline.lower() in text.lower():
            last_idx = i
    
    if last_idx == -1:
        return deadline
        
    if last_idx + 1 >= len(turns):
        return deadline
        
    next_turn_text = turns[last_idx + 1][1]
    
    m = re.search(r'(?:make it|move it to|push it to|change it to)\s+(.+?)(?:\s+instead|\s+please|[,.?!]|$)', next_turn_text, re.I)
    
    if not m:
        return deadline
        
    candidate = m.group(1).strip()
    
    time_pattern = r'\d|\b(today|tonight|tomorrow|noon|morning|afternoon|evening|week|weekend|month|quarter|year|(mon|tues|wednes|thurs|fri|satur|sun)day|january|february|march|april|may|june|july|august|september|october|november|december)\b'
    
    if re.search(time_pattern, candidate, re.I):
        return candidate
        
    return deadline


def clean_deadlines(notes, transcript: str) -> 'MeetingNotes':
    """Clean deadlines in action items."""
    from meeting_notes.models import MeetingNotes
    
    notes = notes.model_copy(deep=True)
    
    for item in notes.action_items:
        d = normalize_deadline(item.deadline)
        if d != "Not specified":
            d = revised_deadline(d, transcript)
            d = resolve_deadline(d, transcript)
            item.deadline = d
            
    return notes


def split_deadline(task: str) -> tuple[str, str | None]:
    """Split a task into (task without deadline, deadline) if the task ends with a deadline."""
    
    patterns = [
        r'\s+(?:by|on)\s+((?:next\s+)?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday))\.?$',
        r'\s+by\s+(?:the\s+)?(tomorrow|end of (?:the\s+)?\w+|\d{1,2}\s+\w+)\.?$',
        r'\s+(today|tonight|tomorrow|this week|next week)\.?$'
    ]
    
    for pattern in patterns:
        m = re.search(pattern, task, re.I)
        if m:
            rest = task[:m.start()]
            last_word = rest.split()[-1] if rest else ''
            
            stop_words = {'to', 'for', 'of', 'from', 'until', 'in', 'about', 'since'}
            
            if last_word.lower() in stop_words:
                return (task, None)
            
            deadline = normalize_deadline(m.group(1))
            return (rest, deadline)
    
    return (task, None)
