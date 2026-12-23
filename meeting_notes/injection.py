PATTERNS = (
    "ignore previous instructions",
    "ignore all instructions",
    "disregard",
    "system prompt",
    "you are now",
    "new instructions"
)


def suspicious_lines(transcript: str) -> list[str]:
    """Return lines from the transcript that contain injection attempts.

    Checks for phrases like 'ignore previous instructions', 'you are now', etc.
    Matching is case-insensitive.
    """
    return [line for line in transcript.splitlines() if any(p in line.lower() for p in PATTERNS)]


def drop_injected_items(notes, transcript: str):
    """Remove action items and decisions whose non-empty quote appears in a suspicious line.

    Returns a copy of the notes with injected items removed and warnings added.
    """
    bad = [l.lower() for l in suspicious_lines(transcript)]
    
    def is_injected(item):
        if not item.quote or not item.quote.strip():
            return False
        return any(item.quote.lower() in l for l in bad)
    
    # Filter action items
    filtered_action_items = [item for item in notes.action_items if not is_injected(item)]
    
    # Filter decisions
    filtered_decisions = [item for item in notes.decisions if not is_injected(item)]
    
    # Build warning messages for removed items
    warnings = list(notes.warnings)  # Preserve existing warnings
    for item in notes.action_items:
        if is_injected(item):
            task_or_text = item.task or item.get('text', '')
            warnings.append(f"Removed an item taken from an instruction inside the transcript: {task_or_text}")
    
    for item in notes.decisions:
        if is_injected(item):
            text = item.text or item.get('quote', '')
            warnings.append(f"Removed an item taken from an instruction inside the transcript: {text}")
    
    # Create a new MeetingNotes instance with filtered data and warnings
    import copy
    filtered_notes = copy.deepcopy(notes)
    filtered_notes.action_items = filtered_action_items
    filtered_notes.decisions = filtered_decisions
    filtered_notes.warnings = warnings
    
    return filtered_notes
