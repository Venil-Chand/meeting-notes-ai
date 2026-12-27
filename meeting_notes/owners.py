import re


from meeting_notes.speakers import split_turns, clean_speaker


VAGUE = {
    "someone", "somebody", "anyone", "we", "us", "the team", "team", "everyone",
    "all of us", "both of us", "tbd", "tbc", "unknown", "n/a", "none", "nobody",
    "they", "he", "she", "them", "you",
    "unassigned", "not specified", "unspecified", "not mentioned", "not stated",
    "not assigned", "not given", "no owner", "no one", "null", "-", "?"
}


def clean_task_text(task: str, owner: str) -> str:
    text = re.sub(rf'^{re.escape(owner)}(?:\s+(?:to|will)\s+|\s*:\s*)', '', task, flags=re.IGNORECASE)
    return text[:1].upper() + text[1:]


def normalize_owner(name: str | None) -> str:
    if name is None:
        return "Unassigned"
    
    # Remove remarks like (implied), (inferred), etc. at the end
    name = re.sub(r'\s*\((?:implied|inferred|assumed|likely|unclear)\)\s*$', '', name, flags=re.IGNORECASE)
    
    # Check for vague words after stripping and removing trailing full stop
    if not name.strip() or name.strip().rstrip('.').lower() in VAGUE:
        return "Unassigned"
    
    parts = [p.strip() for p in re.split(r',|\band\b|&', name) if p.strip()]
    
    if len(parts) > 1:
        return ', '.join(parts)
    
    return name.strip()


def resolve_owner(owner: str, speakers: list[str]) -> str:
    owner = normalize_owner(owner)
    if owner == "Unassigned":
        return owner

    # Capitalise unknown owner names that are all-lower-case
    if owner.islower():
        owner = ' '.join(w.capitalize() for w in owner.split())

    owner_lower = owner.lower().strip()
    matches = []
    for speaker in speakers:
        speaker_clean = clean_speaker(speaker)
        if speaker_clean.lower() == owner_lower:
            return speaker_clean

        first_word_owner = owner.split()[0].lower()
        first_word_speaker = speaker_clean.split()[0].lower()

        if first_word_owner == first_word_speaker:
            matches.append(speaker_clean)

    if len(matches) > 1:
        return "Unassigned"

    if matches:
        return matches[0]

    return owner.strip()


def is_group_promise(owner: str, quote: str, transcript: str) -> bool:
    """Check if the quote is a group promise made by the owner."""
    pattern = r"\W*(?:\w+\W+)?we(?:'ll| will)\b"
    if not re.match(pattern, quote, re.IGNORECASE):
        return False
    
    quote_lower = quote.strip().lower()
    for speaker, text in split_turns(transcript):
        if quote_lower in text.lower():
            return speaker.lower().startswith(owner.lower())
    
    return False


def owner_from_quote(owner: str, quote: str, transcript: str) -> str:
    """Find the person behind an owner such as 'me' using a quote."""
    if is_group_promise(owner, quote, transcript):
        return 'Unassigned'
    
    target_owners = {'i', 'me', 'myself', 'unassigned'}
    
    if owner.lower() not in target_owners:
        return owner
    
    quote_lower = quote.strip().lower()
    first_person = re.match(r"^\W*(?:(?:sure|yes|ok|okay|then|and|so|actually|fine|great)\W+)?(?:i'll|i will|i can|i'm going to|let me)\b", quote_lower)
    
    if not first_person:
        return 'Unassigned'
    
    for speaker, text in split_turns(transcript):
        if quote_lower in text.lower():
            return speaker
    
    return 'Unassigned'


def clean_owners(notes: object, transcript: str) -> object:
    """Clean owners in action items using the transcript."""
    speakers = list(dict.fromkeys(s for s, _ in split_turns(transcript)))
    notes = notes.model_copy(deep=True)
    for item in notes.action_items:
        item.owner = resolve_owner(owner_from_quote(item.owner, item.quote, transcript), speakers)
    return notes
