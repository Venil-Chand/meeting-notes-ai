import re
import re
from typing import List, Dict

from .speakers import split_turns


def find_commitments(transcript: str) -> List[Dict[str, str]]:
    """Find first-person commitments in a transcript.
    
    Args:
        transcript: The meeting transcript text.
        
    Returns:
        A list of dicts with keys 'task', 'owner', and 'quote' for sentences
        starting with 'I'll', 'I will', 'I'm going to', or 'I can take'.
    """
    if not transcript.strip():
        return []
    
    turns = split_turns(transcript)
    commitments = []
    
    # Verbs that indicate a commitment (not questions or hedging)
    COMMITMENT_VERBS = {'book', 'send', 'draft', 'check', 'update', 'write', 
                        'call', 'email', 'share', 'prepare'}
    
    # Words/phrases to skip (hedging, questions)
    SKIP_WORDS = {'think', 'be', 'try', 'see', 'consider'}
    
    for speaker, text in turns:
        # Remove surrounding double quotes from the text
        text = text.strip().strip('"')
        
        # Split into sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)

        pairs = [(s.strip(), clause) for s in sentences for clause in re.split(r",\s+(?:but|and|so)\s+(?=(?:I'll|I will|I'm going to|I can take)\b)", s.strip(), flags=re.IGNORECASE)]

        for sentence, clause in pairs:
            if not clause:
                continue

            m = re.match(r"(I'll|I will|I'm going to|I can take)\s+(.*)", clause, re.IGNORECASE)
            if m:
                cue = m.group(1)
                rest = m.group(2)
                
                # Remove final punctuation from task
                task = rest.rstrip('.!?')
                
                # Skip sentences ending with '?' (questions)
                if sentence.strip().endswith('?'):
                    continue
                
                # Skip tasks starting with hedging words
                first_word = task.split()[0].lower() if task.split() else ''
                if first_word in SKIP_WORDS:
                    continue
                
                # Split on ' and ' followed by a verb from the small list
                parts = re.split(r' and (?=(?:' + '|'.join(COMMITMENT_VERBS) + r')\b)', task)
                
                # Emit one item per part, capitalised
                for part in parts:
                    part = part.strip()
                    if part:
                        task_capitalised = part[0].upper() + part[1:]
                        commitments.append({
                            "task": task_capitalised,
                            "owner": speaker,
                            "quote": sentence
                        })
    
    return commitments


def find_accepted_requests(transcript: str) -> List[Dict[str, str]]:
    """Find accepted requests in a transcript.
    
    A request is '<Name>, can/could/would you <task>?' whose next turn is by that Name 
    and starts with sure, yes, yeah, ok, okay, will do, of course or no problem.
    Also matches '(can|could|would) you <task>, <Name>?' when accepted by Name.
    
    Args:
        transcript: The meeting transcript text.
        
    Returns:
        A list of dicts with keys 'task', 'owner', and 'quote' for accepted requests.
    """
    if not transcript.strip():
        return []
    
    turns = split_turns(transcript)
    ACCEPT = {'sure', 'yes', 'yeah', 'ok', 'okay', 'will do', 'of course', 'no problem'}
    
    accepted = []
    
    for i, (speaker, text) in enumerate(turns):
        if i + 1 >= len(turns):
            continue
        
        # Check if this turn is a request: '<Name>, can/could/would you <task>?'
        m1 = re.search(r'^([A-Z][a-z]+), (?:can|could|would) you (.+?)\?$', text, re.IGNORECASE)
        
        # Check if this turn is a request: '(can|could|would) you <task>, <Name>?'
        m2 = re.search(r'^(?:Can|Could|Would) you (.+?), ([A-Z][a-z]+)\?$', text, re.IGNORECASE)
        
        if not m1 and not m2:
            continue
        
        # Determine name and task from whichever pattern matched
        if m1:
            name = m1.group(1)
            task_raw = m1.group(2).rstrip('.!')
        else:
            name = m2.group(2)
            task_raw = m2.group(1).rstrip('.!')
        
        # Capitalize the task
        task = task_raw[0].upper() + task_raw[1:]
        
        # Check next turn
        next_speaker, next_text = turns[i + 1]
        
        if next_speaker == name and next_text.lower().strip().startswith(tuple(ACCEPT)):
            accepted.append({
                "task": task,
                "owner": name,
                "quote": text
            })
    
    return accepted


def find_assignments(transcript: str) -> List[Dict[str, str]]:
    """Find tasks assigned directly to someone.
    
    Matches sentences like '<Name>, please <task>.' and '<Name> will <task>.'
    where Name is capitalised and not I, We, It, This, That, There, They, He or She.
    
    Args:
        transcript: The meeting transcript text.
        
    Returns:
        A list of dicts with keys 'task', 'owner', and 'quote'.
    """
    if not transcript.strip():
        return []
    
    # Names to exclude
    EXCLUDED = {'I', 'We', 'It', 'This', 'That', 'There', 'They', 'He', 'She'}
    
    assignments = []
    
    turns = split_turns(transcript)
    
    for speaker, text in turns:
        # Remove surrounding double quotes from the text
        text = text.strip().strip('"')
        
        # Split into sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            # Pattern 1: '<Name>, please <task>.'
            m1 = re.match(r'^([A-Z][a-z]+), please (.+?)[.!]?$', sentence)
            if m1:
                name = m1.group(1)
                task_raw = m1.group(2).rstrip('.!')
                
                # Capitalize the task
                task = task_raw[0].upper() + task_raw[1:]
                
                # Skip excluded names
                if name not in EXCLUDED:
                    assignments.append({
                        "task": task,
                        "owner": name,
                        "quote": sentence
                    })
            
            # Pattern 2: '<Name> will <task>.'
            m2 = re.match(r'^([A-Z][a-z]+) will (.+?)[.!]?$', sentence)
            if m2:
                name = m2.group(1)
                task_raw = m2.group(2).rstrip('.!')
                
                # Capitalize the task
                task = task_raw[0].upper() + task_raw[1:]
                
                # Skip excluded names
                if name not in EXCLUDED:
                    assignments.append({
                        "task": task,
                        "owner": name,
                        "quote": sentence
                    })
    
    return assignments


def find_shared_commitments(transcript: str) -> List[Dict[str, str]]:
    """Find shared commitments (We'll / We will) in a transcript.
    
    Matches sentences starting with 'We'll' or 'We will' that are not questions
    and whose task does not start with see, think or try.
    
    Args:
        transcript: The meeting transcript text.
        
    Returns:
        A list of dicts with keys 'task', 'owner' (always 'Unassigned'), and 'quote'.
    """
    if not transcript.strip():
        return []
    
    turns = split_turns(transcript)
    shared_commitments = []
    
    for speaker, text in turns:
        # Remove surrounding double quotes from the text
        text = text.strip().strip('"')
        
        # Split into sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            m = re.match(r"(We'll|We will)\s+(.*)", sentence, re.IGNORECASE)
            if m:
                cue = m.group(1)
                rest = m.group(2)
                
                # Remove final punctuation from task
                task = rest.rstrip('.!')
                
                # Capitalize first letter of task
                task = task[0].upper() + task[1:]
                
                # Skip sentences ending with '?' or tasks starting with see, think, try
                if sentence.endswith('?') or task.split()[0].lower() in {'see', 'think', 'try'}:
                    continue
                
                shared_commitments.append({
                    "task": task,
                    "owner": "Unassigned",
                    "quote": sentence
                })
    
    return shared_commitments


def all_commitments(transcript: str) -> List[Dict[str, str]]:
    """Merge commitments from all sources, deduplicate and sort by transcript position.
    
    Args:
        transcript: The meeting transcript text.
        
    Returns:
        A list of dicts with keys 'task', 'owner', and 'quote' for all commitments,
        deduplicated by (owner, lower-case task) and sorted by where each quote appears
        in the transcript.
    """
    items = find_commitments(transcript) + find_accepted_requests(transcript) + find_assignments(transcript)
    
    seen = set()
    unique_items = []
    
    for item in items:
        key = (item['owner'], item['task'].lower())
        if key not in seen:
            seen.add(key)
            unique_items.append(item)
    
    return sorted(unique_items, key=lambda c: transcript.find(c['quote']))


def trim_task(task: str, names: List[str]) -> str:
    """Trim task text before a comma followed by a speaker name or specific words.

    Args:
        task: The raw task text.
        names: List of speaker names to look for after a comma.

    Returns:
        The trimmed task text, ending before the first comma followed by a name
        or 'you', 'so', 'since', 'because'.
    """
    pattern = r',\s+(?:' + '|'.join(re.escape(name) for name in names + ['you', 'so', 'since', 'because']) + r')\b'
    parts = re.split(pattern, task, maxsplit=1, flags=re.I)
    return parts[0].strip() if parts else task.strip()


def add_missing_commitments(notes, transcript: str):
    """Add commitments the model missed using rule-based detection.

    Args:
        notes: MeetingNotes object containing existing action items.
        transcript: The meeting transcript text.

    Returns:
        A copy of notes with rule-found items appended as ActionItem (deadline 'Not specified')
        unless an existing item has the same owner (case-insensitive) and shares at least half
        of the rule-found task's words, or if quotes match (one contains the other).
    """
    from .models import MeetingNotes, ActionItem

    # Get all commitments from transcript using rule-based detection
    rule_items = all_commitments(transcript)

    if not rule_items:
        return notes.model_copy(deep=True)

    # Convert existing action items to dicts for easier comparison
    existing_items = []
    for item in notes.action_items:
        existing_items.append({
            'task': item.task,
            'owner': item.owner.lower(),
            'quote': item.quote
        })

    new_items = []
    for rule_item in rule_items:
        owner_lower = rule_item['owner'].lower()

        # Trim the task text before comparing
        speakers = split_turns(transcript)
        speaker_names = [name.strip() for name, _ in speakers]
        trimmed_task = trim_task(rule_item['task'], speaker_names)

        task_words = set(trimmed_task.lower().split())

        # Check if any existing item matches this rule-found item
        matched = False
        for existing in existing_items:
            existing_owner_lower = existing['owner']

            # First: both normalised quotes are not empty and one contains the other
            def normalize_quote(q):
                q = q.lower()
                q = re.sub(r'[^\w\s]', '', q)
                q = ' '.join(q.split())
                return q

            norm_rule_quote = normalize_quote(rule_item['quote'])
            norm_existing_quote = normalize_quote(existing['quote'])

            if norm_rule_quote and norm_existing_quote:
                if (norm_rule_quote in norm_existing_quote or norm_existing_quote in norm_rule_quote):
                    matched = True
                    break

            # Second: more than half of the found commitment's key words are among the key words of the existing item's task
            STOP_WORDS = {'the', 'a', 'an', 'to', 'for', 'by', 'of', 'and', 'on', 'in', 'it', 'them', 'you', 'my'}

            def get_key_words(text):
                words = re.findall(r"[a-z']+", text.lower())
                return set(w for w in words if w not in STOP_WORDS)

            rule_key_words = get_key_words(trimmed_task)
            existing_key_words = get_key_words(existing['task'])

            if len(rule_key_words) > 0 and len(rule_key_words & existing_key_words) * 2 >= len(rule_key_words):
                matched = True
                break

            # Skip items of other owners
            if existing_owner_lower != owner_lower:
                continue

        if not matched:
            new_items.append({
                'task': trimmed_task,
                'owner': rule_item['owner'],
                'quote': rule_item['quote'],
                'deadline': 'Not specified'
            })

    # Create new action items and append to notes
    for item_dict in new_items:
        notes = notes.model_copy(deep=True)
        notes.action_items.append(ActionItem(
            task=item_dict['task'],
            owner=item_dict['owner'],
            quote=item_dict['quote'],
            deadline='Not specified'
        ))

    return notes


def commitment_hints(transcript: str) -> str:
    """Generate a hint list of commitments from the transcript.
    
    Args:
        transcript: The meeting transcript text.
        
    Returns:
        A string with lines '- <owner>: <quote>' for each commitment, joined by newlines,
        or an empty string if no commitments are found.
    """
    return '\n'.join(f"- {c['owner']}: {c['quote']}" for c in find_commitments(transcript))
