import re
from typing import List, Dict

from meeting_notes.speakers import split_turns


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
            m = re.match(r"(I'll|I will|I'm going to|I can(?= take))\s+(.*)", sentence, re.IGNORECASE)
            if not m:
                continue
            
            cue = m.group(1)
            task_part = m.group(2)
            
            task = task_part.rstrip('.!')
            if not task:
                continue
            
            task = task[0].upper() + task[1:]
            
            # Skip questions
            if sentence.endswith('?'):
                continue
            
            # Skip hedged commitments (think, be, try, see, consider, not, never, have to, let you know)
            if re.match(r'(think|be|try|see|consider|not|never|have to|let you know)\b', task, re.IGNORECASE):
                continue
            
            commitments.append({
                "task": task,
                "owner": speaker,
                "quote": sentence.strip()
            })

    return commitments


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

    return accepted_requests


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
