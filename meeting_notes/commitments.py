import re
from typing import List, Dict

from meeting_notes.models import MeetingNotes
from meeting_notes.speakers import split_turns

POINTS_BACK = r"(?:do|make|move|handle|sort|look into|take care of) (?:that|it|this)\b"


def find_commitments(transcript: str) -> List[Dict[str, str]]:
    """Find first-person commitments in a transcript.
    
    Returns a list of dicts with keys 'task', 'owner', and 'quote'.
    Matches sentences starting with 'I'll', 'I will', 'I'm going to', or 'I can take'.
    Skips sentences whose task starts with think, be, try, see, consider, not, never, have to or let you know, 
    and sentences ending with '?'.
    """
    if not transcript:
        return []

    commitments = []
    for speaker, text in split_turns(transcript):
        text = text.strip().strip('"')
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        for sentence in sentences:
            start = re.sub(r"^(?:(?:ok|okay|yes|yeah|sure|right|fine|alright|great|no problem|of course),\s+)?(?:(?:then|so|and|but)\s+(?=I))?", '', sentence, flags=re.IGNORECASE)
            m = re.match(r"(I'll|I will|I'm going to|I can(?= take))\s+(.*)", start, re.IGNORECASE)
            if not m:
                continue

            cue = m.group(1)
            task_part = m.group(2)

            # Skip questions and hedged commitments for the unsplit task (if any)
            task = task_part.rstrip('.!')

            # Skip questions
            if sentence.endswith('?'):
                continue

            # Skip hedged commitments (think, be, try, see, consider, not, never, have to, let you know)
            if re.match(r'(think|be|try|see|consider|not|never|have to|let you know)\b', task, re.IGNORECASE):
                continue

            # Split on ' and ' followed by a verb from the allowed list
            parts = re.split(r' and (?=(?:book|send|draft|check|update|write|call|email|share|prepare)\b)', task)

            for part in parts:
                if not part.strip():
                    continue

                part_task = part[0].upper() + part[1:]

                commitments.append({
                    "task": part_task,
                    "owner": speaker,
                    "quote": sentence.strip()
                })

    return [c for c in commitments if not re.match(POINTS_BACK, c['task'], re.IGNORECASE)]


def find_accepted_requests(transcript: str) -> List[Dict[str, str]]:
    """Find requests that were accepted in a transcript.
    
    Returns a list of dicts with keys 'task', 'owner', and 'quote'.
    Matches sentences like '<Name>, can/could/would you <task>?' where the next turn
    is by that Name and starts with sure, yes, yeah, ok, okay, will do, of course or no problem.
    """
    if not transcript:
        return []

    turns = split_turns(transcript)
    accepted_requests = []

    for i in range(len(turns)):
        speaker, text = turns[i]
        
        # Look for a request pattern: Name, can/could/would you <task>?
        m = re.search(r'([A-Z][a-z]+), (?:can|could|would) you (.+?)\?', text)
        if not m:
            continue
        
        name = m.group(1)
        task_part = m.group(2)
        
        # Check if the next turn is by that person and starts with an acceptance word
        if i + 1 < len(turns):
            next_speaker, next_text = turns[i + 1]
            
            if next_speaker == name:
                # Normalize the response text
                response = next_text.lower().strip(' "')
                
                # Check for acceptance words with word boundary
                if re.match(r'(sure|yes|yeah|ok|okay|will do|of course|no problem)\b', response):
                    task = task_part[0].upper() + task_part[1:]
                    
                    accepted_requests.append({
                        "task": task,
                        "owner": name,
                        "quote": text.strip()
                    })

    return [c for c in accepted_requests if not re.match(POINTS_BACK, c['task'], re.IGNORECASE)]


SHARED_VERBS = ("ask", "book", "buy", "call", "check", "contact", "draft", "email",
                "finish", "invite", "order", "prepare", "print", "publish", "send",
                "share", "tell", "update", "write")

def find_shared_commitments(transcript: str) -> List[Dict[str, str]]:
    """Find shared commitments (unassigned tasks) in a transcript.

    Returns a list of dicts with keys 'task', 'owner' (always 'Unassigned'), and 'quote'.
    Matches sentences starting with 'We'll', 'We will', 'Somebody should', 'Someone must',
    'Someone has to', or 'Someone needs to', where the task starts with a clear action verb.
    Skips questions, hedged verbs (think, be, try, see, consider), and non-action verbs.
    """
    if not transcript:
        return []

    commitments = []
    for speaker, text in split_turns(transcript):
        text = text.strip().strip('"')
        sentences = re.split(r'(?<=[.!?])\s+', text)

        for sentence in sentences:
            # Skip questions
            if sentence.endswith('?'):
                continue

            m = re.match(r"(We'll|We will|(?:Somebody|Someone) (?:should|must|has to|needs to))\s+(.+)", sentence)
            if not m:
                continue

            task_part = m.group(2).rstrip('.!').strip()
            if not task_part:
                continue

            # Check if the first word is a shared verb
            first_word = task_part.split()[0].lower()
            if first_word not in SHARED_VERBS:
                continue

            task = task_part[0].upper() + task_part[1:]

            commitments.append({
                "task": task,
                "owner": "Unassigned",
                "quote": sentence.strip()
            })

    return commitments


def key_words(text: str) -> set[str]:
    """Return the set of important lower-case words in text, excluding small and time words."""
    words = set(re.findall(r"[a-z0-9']+", text.lower()))
    stop_words = {'the', 'a', 'an', 'to', 'for', 'by', 'of', 'and', 'on', 'in', 'at', 'with', 'it', 'them', 'you', 'my', 'next', 'this', 'week', 'month', 'today', 'tomorrow', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'}
    return words - stop_words


def all_commitments(transcript: str) -> List[Dict[str, str]]:
    """Merge all commitment sources, deduplicate by (owner, lower-case task), and sort by quote position.

    Combines results from find_commitments, find_accepted_requests, find_assignments, and find_shared_commitments.
    Removes duplicates using a set of (owner, lowercase_task) pairs.
    Sorts the final list by the index where each quote appears in the transcript.
    """
    items = (
        find_commitments(transcript) +
        find_accepted_requests(transcript) +
        find_assignments(transcript) +
        find_shared_commitments(transcript)
    )

    seen = set()
    unique_items = []
    for item in items:
        key = (item["owner"], item["task"].lower())
        if key not in seen:
            seen.add(key)
            unique_items.append(item)

    return sorted(unique_items, key=lambda c: transcript.find(c["quote"]))


def add_missing_commitments(notes: MeetingNotes, transcript: str) -> MeetingNotes:
    """Add commitments found by rule-based search that were missed by the model.

    Appends items from all_commitments(transcript) as ActionItems with deadline 'Not specified' unless
    an existing item has the same quote (one contains the other), or when an item of another owner
    contains all of its key words, or when an item of the same owner contains more than half of the
    key words.
    """
    from meeting_notes.models import MeetingNotes, ActionItem

    notes_copy = notes.model_copy(deep=True)
    all_items = all_commitments(transcript)

    def normalise_quote(q: str) -> str:
        if not q:
            return ''
        return ' '.join(q.lower().rstrip('.,!?;:').split())

    for c in all_items:
        wanted = key_words(c['task'])

        # Check if an existing item covers this commitment
        covered = False
        for a in notes_copy.action_items:
            # Rule a) both normalised quotes are not empty and one contains the other, whoever owns the item
            norm_c = normalise_quote(c['quote'])
            norm_a = normalise_quote(a.quote)
            if norm_c and norm_a and (norm_c in norm_a or norm_a in norm_c):
                covered = True
                break

            # Rule b) the item has the same owner and contains more than half of wanted, as now
            if a.owner.lower() == c['owner'].lower():
                a_wanted = key_words(a.task)
                if len(wanted & a_wanted) * 2 > len(wanted):
                    covered = True
                    break

            # Rule c) the item has another owner and contains all of wanted, and wanted is not empty
            elif a.owner.lower() != c['owner'].lower():
                if wanted and wanted.issubset(a_wanted := key_words(a.task)):
                    covered = True
                    break

        if not covered:
            notes_copy.action_items.append(ActionItem(
                task=c['task'],
                owner=c['owner'],
                deadline='Not specified',
                quote=c['quote']
            ))

    return notes_copy


def find_assignments(transcript: str) -> List[Dict[str, str]]:
    """Find tasks assigned directly to someone in a transcript.
    
    Returns a list of dicts with keys 'task', 'owner', and 'quote'.
    Matches sentences '<Name>, please <task>.' and '<Name> will <task>.' where Name is one of the speakers.
    Skips sentences whose task starts with be, not or never.
    """
    if not transcript:
        return []

    names = {speaker for speaker, _ in split_turns(transcript)}
    assignments = []

    for speaker, text in split_turns(transcript):
        text = text.strip().strip('"')
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        for sentence in sentences:
            # Pattern 1: '<Name>, please <task>.'
            m1 = re.match(r'^([A-Z][a-z]+), please (.+?)[.!]?$', sentence, re.IGNORECASE)
            if m1:
                name = m1.group(1)
                task_part = m1.group(2).rstrip('.!')
                
                # Check if the name is a speaker
                if name in names:
                    task = task_part[0].upper() + task_part[1:]
                    
                    # Skip tasks starting with be, not or never
                    if not re.match(r'(be|not|never)\b', task, re.IGNORECASE):
                        assignments.append({
                            "task": task,
                            "owner": name,
                            "quote": sentence.strip()
                        })
                continue
            
            # Pattern 2: '<Name> will <task>.'
            m2 = re.match(r'^([A-Z][a-z]+) will (.+?)[.!]?$', sentence, re.IGNORECASE)
            if m2:
                name = m2.group(1)
                task_part = m2.group(2).rstrip('.!')
                
                # Check if the name is a speaker
                if name in names:
                    task = task_part[0].upper() + task_part[1:]
                    
                    # Skip tasks starting with be, not or never
                    if not re.match(r'(be|not|never)\b', task, re.IGNORECASE):
                        assignments.append({
                            "task": task,
                            "owner": name,
                            "quote": sentence.strip()
                        })

    return assignments
