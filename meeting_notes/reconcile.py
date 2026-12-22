import re
from typing import List

from meeting_notes.models import ActionItem, Decision, MeetingNotes, OpenQuestion


def dedupe_action_items(items: List[ActionItem]) -> List[ActionItem]:
    """Deduplicate action items by owner and task similarity.

    Keeps the first item for each (owner, task) pair where tasks are similar
    (>= 0.85 similarity after normalization). Normalization removes punctuation,
    lowercases, and normalizes whitespace.
    """
    if not items:
        return []

    # Group by owner (case-insensitive)
    by_owner: dict[str, List[ActionItem]] = {}
    for item in items:
        key = item.owner.lower()
        if key not in by_owner:
            by_owner[key] = []
        by_owner[key].append(item)

    result: List[ActionItem] = []
    
    for owner_key, group in by_owner.items():
        # Sort group by original order (stable)
        sorted_group = sorted(group, key=lambda x: items.index(x))
        
        # Keep track of which normalized tasks we've already seen in this owner group
        seen_normalized_tasks: dict[str, ActionItem] = {}
        
        for item in sorted_group:
            norm_task = _normalize(item.task)
            
            if norm_task not in seen_normalized_tasks:
                # First time seeing this normalized task for this owner
                seen_normalized_tasks[norm_task] = item
                result.append(item)
            else:
                # We've seen a task with the same normalized form before
                existing = seen_normalized_tasks[norm_task]
                
                # Check similarity with the existing task
                if _similarity(existing.task, item.task) >= 0.85:
                    # Skip duplicate (keep existing)
                    continue
                else:
                    # Not similar enough, keep both
                    result.append(item)

    return result


def _normalize(s: str) -> str:
    s = s.lower()
    s = re.sub(r'[^\w\s]', '', s)
    return ' '.join(s.split())


def _similarity(a: str, b: str) -> float:
    try:
        import difflib
        return difflib.SequenceMatcher(None, _normalize(a), _normalize(b)).ratio()
    except ImportError:
        # Fallback if difflib is not available (shouldn't happen in standard lib)
        return 0.0


def apply_corrections(items: List[ActionItem], transcript: str) -> List[ActionItem]:
    """Apply corrections from the transcript to action items.

    For each sentence matching 'I meant (the) A, not (the) B', replace B with A
    (case-insensitive) in tasks that contain B. Returns new items.
    """
    if not items:
        return []

    pattern = r'I meant (?:the )?([^,.]+?),? not (?:the )?([^,.]+)'
    
    for match in re.finditer(pattern, transcript, re.I):
        a = match.group(1).strip()
        b = match.group(2).strip()
        
        # Create new items with corrected tasks
        new_items: List[ActionItem] = []
        for item in items:
            if b.lower() in item.task.lower():
                # Replace B with A (case-insensitive)
                corrected_task = re.sub(re.escape(b), a, item.task, flags=re.I)
                new_items.append(ActionItem(task=corrected_task, owner=item.owner, 
                                          deadline=item.deadline, quote=item.quote))
            else:
                new_items.append(item)
        
        return new_items

    return items


def apply_reassignments(items: List[ActionItem], transcript: str) -> List[ActionItem]:
    """Apply reassignments from the transcript to action items.

    For patterns like '<Name> will take (over) (the) X instead' or 
    '<Name> will do (the) X instead', find all action items that share a key word
    (3+ letters, excluding 'the', 'and', 'for', 'with') with X and assign them to Name.

    Returns new items with updated owners.
    """
    STOP = {'the', 'and', 'for', 'with'}
    
    if not items:
        return []

    # Find all reassignment patterns in the transcript
    pattern = r'([A-Z][a-z]+) will (?:take|do)(?: over)? (?:the )?(.+?) instead'
    
    new_items: List[ActionItem] = list(items)
    
    for match in re.finditer(pattern, transcript):
        new_owner = match.group(1).strip()
        x_text = match.group(2).strip().lower()
        
        # Extract key words from X (3+ letters, not stop words)
        keys = {w for w in x_text.split() if len(w) >= 3 and w not in STOP}
        
        # Create new items with updated owners
        new_items: List[ActionItem] = []
        for item in items:
            task_lower = item.task.lower()
            
            # Check if any key word from X appears in the task
            for key in keys:
                if key in task_lower:
                    # Reassign to the new owner
                    new_items.append(ActionItem(
                        task=item.task, 
                        owner=new_owner, 
                        deadline=item.deadline, 
                        quote=item.quote
                    ))
                    break
            else:
                # No match found, keep original owner
                new_items.append(item)

    return new_items


def remove_withdrawn(items: List[ActionItem], transcript: str) -> List[ActionItem]:
    """Remove action items that were withdrawn in the transcript.

    Detects phrases like 'never mind (the) X', 'forget (about) (the) X', 
    or 'no need to X' where X ends at a comma, full stop, or 'after all'.
    
    For each such phrase, extract key words from X (3+ letters, not the/and/for/with).
    Remove any action item whose task shares a key word with X.

    Also handles 'scratch that' by removing the item whose quote matches the 
    sentence immediately preceding 'scratch that' in the same turn.

    Returns filtered list of items.
    """
    if not items:
        return []

    # Pattern to match withdrawal phrases
    pattern = r'(?:never mind|forget(?: about)?|no need to)\s+(?:the\s+)?(.+?)(?:,|\.|\s+after all|$)'
    
    STOP_WORDS = {'the', 'and', 'for', 'with'}
    
    # Find all withdrawal phrases and their key words
    withdrawn_keys: set[str] = set()
    
    for match in re.finditer(pattern, transcript, re.I):
        x_text = match.group(1).strip().lower()
        
        # Extract key words from X (3+ letters, not stop words)
        keys = {w for w in x_text.split() if len(w) >= 3 and w not in STOP_WORDS}
        withdrawn_keys.update(keys)
    
    # Handle 'scratch that' - remove item whose quote equals the sentence before it
    scratch_removed_quotes: set[str] = set()
    turns = _split_turns(transcript)
    
    for speaker, turn_text in turns:
        if 'scratch that' in turn_text.lower():
            # Find index of 'scratch that' (case-insensitive)
            idx = turn_text.lower().find('scratch that')
            if idx != -1:
                # Get text before 'scratch that'
                prev_sentence = turn_text[:idx].strip()
                scratch_removed_quotes.add(prev_sentence)
    
    # Filter items: keep only those whose task doesn't share any key word with withdrawn_keys
    # AND whose quote is not in scratch_removed_quotes
    result: List[ActionItem] = []
    for item in items:
        task_lower = item.task.lower()
        
        # Check if any withdrawn key word appears in the task
        has_overlap = False
        for key in withdrawn_keys:
            if key in task_lower:
                has_overlap = True
                break
        
        # Check if quote matches a scratch that sentence
        is_scratch = item.quote in scratch_removed_quotes
        
        if not has_overlap and not is_scratch:
            result.append(item)
    
    return result


def _split_turns(text: str) -> list[tuple[str, str]]:
    """Split transcript into turns (speaker, text)."""
    turns = []
    current_turn = ""
    current_speaker = ""
    
    # Simple split by speaker pattern like "Name:" or "Speaker:"
    parts = re.split(r'([A-Z][a-z]+):', text)
    
    if len(parts) == 1:
        # No speakers found, treat as single turn
        return [("Unknown", text)]
    
    for i, part in enumerate(parts):
        if not part.strip():
            continue
        
        if i % 2 == 0:
            current_speaker = "Unknown"
            current_turn += part + " "
        else:
            speaker_name = part.strip()
            current_turn += parts[i+1] + " "
            turns.append((speaker_name, current_turn))
    
    return turns


def dedupe_notes(notes: MeetingNotes) -> MeetingNotes:
    """Deduplicate decisions and open questions by text similarity.

    Keeps only the first item of each lower-cased, punctuation-free, space-collapsed text.
    Returns a copy of the notes with deduplicated lists.
    """
    # Deduplicate decisions
    seen_decisions: set[str] = set()
    deduped_decisions: List[Decision] = []
    
    for decision in notes.decisions:
        norm_text = _normalize(decision.text)
        
        if norm_text not in seen_decisions:
            seen_decisions.add(norm_text)
            deduped_decisions.append(decision)
    
    # Deduplicate open questions
    seen_questions: set[str] = set()
    deduped_questions: List[OpenQuestion] = []
    
    for question in notes.open_questions:
        norm_text = _normalize(question.text)
        
        if norm_text not in seen_questions:
            seen_questions.add(norm_text)
            deduped_questions.append(question)
    
    # Return a copy with updated lists
    return notes.model_copy(update={
        'decisions': deduped_decisions,
        'open_questions': deduped_questions
    })


def reconcile_notes(notes: MeetingNotes, transcript: str) -> MeetingNotes:
    """Reconcile action items in a fixed order.

    Applies corrections, reassignments, withdrawals, and deduplication in sequence.
    Returns a copy of notes with reconciled action_items and deduplicated decisions/open_questions.
    """
    items = notes.action_items
    
    # Chain the functions in that order on notes.action_items
    items = apply_corrections(items, transcript)
    items = apply_reassignments(items, transcript)
    items = remove_withdrawn(items, transcript)
    items = dedupe_action_items(items)
    
    # Return a copy with updated action_items and deduplicated decisions/open_questions
    return dedupe_notes(notes.model_copy(update={'action_items': items}))
