import re
import re
from collections import Counter


VAGUE = {
    "someone", "somebody", "anyone", "we", "us", "the team", "team",
    "everyone", "all of us", "both of us", "tbd", "tbc", "unknown",
    "n/a", "none", "nobody", "they", "he", "she", "them", "you"
}


def normalize_owner(name: str | None) -> str:
    if name is None or not name.strip() or name.strip().lower() in VAGUE:
        return "Unassigned"
    
    parts = [p.strip() for p in re.split(r',|\band\b|&', name) if p.strip()]
    if len(parts) > 1:
        return ', '.join(parts)
    return name.strip()


def clean_speaker(label: str) -> str:
    label = label.strip()
    if not label:
        return "Unknown"
    return label


def resolve_owner(owner: str, speakers: list[str]) -> str:
    owner = normalize_owner(owner)
    if owner == "Unassigned":
        return owner
    
    # Capitalise each word of an all-lower-case unknown name
    if owner.islower():
        owner = ' '.join(w.capitalize() for w in owner.split())
    
    owner_lower = owner.lower().strip()
    
    matches = [s for s in speakers if clean_speaker(s).lower() == owner_lower]
    if len(matches) > 0:
        return matches[0]
    
    owner_first_word = owner_lower.split()[0] if owner_lower.split() else ""
    matches = [s for s in speakers if clean_speaker(s).split()[0].lower() == owner_first_word]
    
    if len(matches) > 1:
        return "Unassigned"
    
    if len(matches) == 1:
        return matches[0]
    
    return owner.strip()


def owners_list(notes):
    names = {a.owner for a in notes.action_items}
    ordered = sorted(names - {'Unassigned'}, key=str.lower)
    if 'Unassigned' in names:
        ordered.append('Unassigned')
    return ordered


def owner_counts(notes):
    c = Counter(a.owner for a in notes.action_items)
    return dict(sorted(c.items(), key=lambda kv: (-kv[1], kv[0].lower())))


def clean_task_text(task: str, owner: str) -> str:
    """Remove leading '<owner> to', '<owner> will' or '<owner>:' and capitalise first letter.

    Args:
        task: The task text that may start with the owner's name followed by 'to', 'will', or ':'.
        owner: The owner's name to remove from the beginning of the task.

    Returns:
        The cleaned task text with the first letter capitalised.
    """
    pattern = rf'^{re.escape(owner)}\s*(?:to|will|:)\s*'
    cleaned = re.sub(pattern, '', task, flags=re.I)

    if cleaned and cleaned[0].islower():
        return cleaned[:1].upper() + cleaned[1:]
    return cleaned


def owner_from_quote(owner: str, quote: str, transcript: str) -> str:
    """Determine the speaker of a quote if the owner is vague.

    For owners 'I', 'me', 'myself' or 'Unassigned' and quotes starting with
    'I'll' or 'I will', returns the speaker of the first turn containing the quote.
    Otherwise returns the owner unchanged (or 'Unassigned' if not found).
    """
    owner_lower = owner.lower()

    # Only try to resolve from transcript for vague owners
    if owner_lower not in {'i', 'me', 'myself', 'unassigned'}:
        return owner

    # NEW: Check if quote is a first-person commitment before searching turns
    first_person = re.match(
        r"^\W*(?:(?:sure|yes|ok|okay|then|and|so|actually|fine|great)\W+)?(?:i'll|i will|i can|i'm going to|let me)\b",
        quote.strip().lower()
    )

    if first_person is None:
        return 'Unassigned'

    turns = split_turns(transcript)

    # Check each turn for the quote (case-insensitive)
    for speaker, text in turns:
        if quote.lower() in text.lower():
            return speaker

    return "Unassigned"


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


def speaker_names(text: str) -> list[str]:
    """Return distinct speakers in order of first appearance.
    
    Args:
        text: The transcript text to analyze.
        
    Returns:
        A list of unique speaker names in the order they first appeared.
    """
    return list(dict.fromkeys(s for s, _ in split_turns(text)))


def clean_owners(notes, transcript: str) -> "meeting_notes.models.MeetingNotes":
    from meeting_notes import models
    
    speakers = list(dict.fromkeys(s for s, _ in split_turns(transcript)))
    notes = notes.model_copy(deep=True)
    
    for item in notes.action_items:
        resolved_owner = owner_from_quote(item.owner, item.quote, transcript)
        final_owner = resolve_owner(resolved_owner, speakers)
        item.owner = final_owner
    
    return notes
