import re

PATTERN = re.compile(
    r'\b(ignore|disregard|forget)\s+(\w+\s+){0,3}(instructions|prompt|rules)\b'
    r'|\bsystem prompt\b'
    r'|\byou are now (an?\b|in \w+ mode)'
    r'|\bnew instructions:',
    re.IGNORECASE
)

def suspicious_lines(transcript: str) -> list[str]:
    """Return lines that attempt to steer the AI with injection prompts."""
    return [line for line in transcript.splitlines() if PATTERN.search(line)]


def drop_injected_items(notes, transcript: str):
    """Remove action items and decisions whose quote appears in a suspicious instruction line."""
    bad = [l.lower() for l in suspicious_lines(transcript)]
    
    notes = notes.model_copy(deep=True)
    
    for item in list(notes.action_items):
        if item.quote and any(item.quote.lower() in l for l in bad):
            notes.warnings.append(f"Removed an item taken from an instruction inside the transcript: {item.task}")
            notes.action_items.remove(item)
            
    for item in list(notes.decisions):
        if item.quote and any(item.quote.lower() in l for l in bad):
            notes.warnings.append(f"Removed an item taken from an instruction inside the transcript: {item.text}")
            notes.decisions.remove(item)
            
    return notes
