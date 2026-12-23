import re


def normalize_deadline(text: str | None) -> str:
    if text is None or not text.strip():
        return "Not specified"
    
    t = ' '.join(text.split()).rstrip('.')
    t = re.sub(r'^by\s+', '', t, flags=re.I)
    
    NAMES = {
        'january', 'february', 'march', 'april', 'may', 'june',
        'july', 'august', 'september', 'october', 'november', 'december',
        'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'
    }
    
    words = t.split()
    result_words = [w.capitalize() if w.lower() in NAMES else w for w in words]
    
    return ' '.join(result_words)


def revised_deadline(deadline: str, transcript: str) -> str:
    """Return the new deadline from a revision phrase after the last mention of the deadline.
    
    Args:
        deadline: The original deadline to look for (case-insensitive).
        transcript: The full meeting transcript.
        
    Returns:
        The new deadline if found in a 'make it', 'move it to', 'push it to' or 
        'change it to' phrase following the last mention of the deadline, otherwise
        the original deadline unchanged.
    """
    from meeting_notes.speakers import split_turns
    
    turns = split_turns(transcript)
    
    if not turns:
        return deadline
    
    # Find the last index whose text contains the deadline (case-insensitive)
    last_index = None
    for i, (speaker, text) in enumerate(turns):
        if deadline.lower() in text.lower():
            last_index = i
    
    if last_index is None:
        return deadline
    
    # Check if there is a next turn
    if last_index + 1 >= len(turns):
        return deadline
    
    next_turn_text = turns[last_index + 1][1]
    
    # Search for revision phrases
    pattern = r'(?:make it|move it to|push it to|change it to)\s+(.+?)(?:\s+instead|\s+please|[,.?!]|$)'
    match = re.search(pattern, next_turn_text, flags=re.I)
    
    if match:
        new_deadline = match.group(1).strip()
        # Normalize the new deadline
        return normalize_deadline(new_deadline)
    
    return deadline


def combine_deadlines(deadlines: list[str]) -> str:
    """Combine a list of deadlines, handling conflicts and 'Not specified'.
    
    Args:
        deadlines: A list of deadline strings.
        
    Returns:
        A single string representing the combined deadlines.
        - If all are 'Not specified', returns 'Not specified'.
        - If there is exactly one unique deadline (ignoring case), returns it.
        - If there are two or more unique deadlines, returns them joined with ' or ' and '(conflicting)'.
    """
    # Filter out 'Not specified' entries
    filtered = [d for d in deadlines if d.lower() != "not specified"]
    
    if not filtered:
        return "Not specified"
    
    # Normalize each deadline to a canonical form for comparison (lowercase, stripped)
    normalized = [d.lower().strip() for d in filtered]
    
    # Remove duplicates while preserving order of first occurrence
    unique_normalized = list(dict.fromkeys(normalized))
    
    if len(unique_normalized) == 1:
        return normalize_deadline(filtered[0])
    
    # Multiple unique deadlines found - they are conflicting
    unique_original = [d for d, norm in zip(deadlines, normalized) if norm in unique_normalized]
    return ' or '.join(unique_original) + ' (conflicting)'


def is_vague_deadline(text: str) -> bool:
    """Check if a deadline phrase is vague.
    
    Args:
        text: The deadline text to check.
        
    Returns:
        True if the text matches vague patterns like 'soon', 'ASAP', etc.
    """
    return text.strip().lower() in {'soon', 'asap', 'later', 'at some point', 'when possible'}


def is_explicit_date(text: str) -> bool:
    """Check if the text represents an explicit calendar date.
    
    Args:
        text: The text to check.
        
    Returns:
        True if it matches explicit date patterns, False otherwise.
    """
    MONTHS = 'january|february|march|april|may|june|july|august|september|october|november|december'
    DAY = r'\d{1,2}(st|nd|rd|th)?'
    
    PATTERNS = [
        r'^' + DAY + r' (' + MONTHS + r')( \d{4})?$',
        r'^(' + MONTHS + ') ' + DAY + r'(, \d{4})?$',
        r'^\d{4}-\d{2}-\d{2}$'
    ]
    
    return any(re.match(p, text.strip(), re.IGNORECASE) for p in PATTERNS)


def resolve_deadline(deadline: str, transcript: str) -> str:
    """Resolve a deadline by adding an explicit date if found in the transcript.
    
    Args:
        deadline: The deadline string to look for.
        transcript: The full meeting transcript.
        
    Returns:
        The deadline with an explicit date appended if found, otherwise unchanged.
        Skips 'Not specified'.
    """
    if deadline.lower() == "not specified":
        return deadline
    
    m = re.search(re.escape(deadline) + r"(?:, (?:that's|which is|i\.e\.) |\s*\()([^.)]+)", transcript, re.I)
    
    if m and is_explicit_date(m.group(1).strip()):
        return f'{deadline} ({m.group(1).strip()})'
    
    return deadline


def clean_deadlines(notes, transcript: str):
    """Clean deadlines in action items.
    
    Args:
        notes: A MeetingNotes object.
        transcript: The meeting transcript.
        
    Returns:
        A new MeetingNotes object with cleaned deadlines.
    """
    from meeting_notes.models import ActionItem
    
    notes = notes.model_copy(deep=True)
    
    for item in notes.action_items:
        if isinstance(item, ActionItem):
            d = item.deadline
            normalized = normalize_deadline(d)
            revised = revised_deadline(normalized, transcript)
            resolved = resolve_deadline(revised, transcript)
            item.deadline = resolved
    
    return notes


def split_deadline(task: str) -> tuple[str, str | None]:
    """Split a task ending with a deadline into (task without deadline, deadline).

    Matches patterns like 'by Friday', 'on Thursday.', 'by tomorrow', 'today', etc.
    Returns (task, None) if no matching deadline pattern is found or if the deadline
    belongs to the task (e.g., 'Prepare the plan for next week').
    """
    import re

    # Pattern 1: 'by' or 'on' followed by a weekday (optionally 'next')
    p1 = r'\s+(?:by|on)\s+((?:next\s+)?(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday))\.?$'

    # Pattern 2: 'by' followed by tomorrow, end of week/month, or day/month
    p2 = r'\s+by\s+(?:the\s+)?(tomorrow|end of (?:the\s+)?\w+|\d{1,2}\s+\w+)\.?$'

    # Pattern 3: today, tonight, tomorrow, this week, next week
    p3 = r'\s+(today|tonight|tomorrow|this week|next week)\.?$'

    for pattern in (p1, p2, p3):
        m = re.search(pattern, task, re.I)
        if m:
            rest = task[:m.start()]
            last_word = rest.split()[-1].lower() if rest else ''
            stop_words = {'to', 'for', 'of', 'from', 'until', 'in', 'about', 'since'}
            if last_word in stop_words:
                return (task, None)
            deadline_text = m.group(1).strip()
            # Normalize the deadline text (capitalize weekdays, months, etc.)
            t = deadline_text.strip()
            t = re.sub(r'^by\s+', '', t, flags=re.I)
            NAMES = {
                'january', 'february', 'march', 'april', 'may', 'june',
                'july', 'august', 'september', 'october', 'november', 'december',
                'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'
            }
            words = t.split()
            normalized_words = [w.capitalize() if w.lower() in NAMES else w for w in words]
            return (rest, ' '.join(normalized_words))

    return (task, None)


def task_without_deadline(task: str, deadline: str) -> str:
    """Remove a trailing ' by <deadline>' or ' <deadline>' from the task text.
    
    Args:
        task: The action item task text.
        deadline: The deadline string to remove (case-insensitive).
        
    Returns:
        The task text with the trailing deadline phrase removed, or unchanged if no match.
    """
    return re.sub(r'\s+(?:by\s+)?' + re.escape(deadline) + r'\.?$', '', task, flags=re.I)
