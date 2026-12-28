import re
from typing import List, Dict, Set

from meeting_notes.speakers import split_turns


ACCEPTED_RESPONSES = {
    'sure', 'yes', 'yeah', 'ok', 'okay', 'will do', 'of course', 'no problem'
}

CUES = {
    "I'll": r"(I'll)\s+(.*)",
    "I will": r"(I will)\s+(.*)",
    "I'm going to": r"(I'm going to)\s+(.*)",
    "I can take": r"(I can take)\s+(.*)",
}


def find_commitments(transcript: str) -> List[Dict[str, str]]:
    """Find first-person commitments in a transcript.

    Matches sentences starting with 'I'll', 'I will', 'I'm going to', or 'I can take'.
    Returns dicts with keys: task, owner, quote.

    The task is extracted after the cue, with the first letter capitalised and the final
    full stop removed. For 'I can take', the task starts with 'Take'.
    """
    turns = split_turns(transcript)
    if not turns:
        return []

    results = []
    for speaker, text in turns:
        # Clean up text by removing surrounding double quotes and stripping whitespace
        clean_text = text.strip().strip('"')

        # Split into sentences at punctuation followed by whitespace
        sentences = re.split(r'(?<=[.!?])\s+', clean_text)
        pairs = [(s.strip(), clause) for s in sentences for clause in re.split(r",\s+(?:but|and|so)\s+(?=(?:I'll|I will|I'm going to|I can take)\b)", s.strip(), flags=re.IGNORECASE)]

        for sentence, clause in pairs:
            if not clause.strip():
                continue

            m = re.match(r"(I'll|I will|I'm going to|I can(?= take))\s+(.*)", clause)
            if m:
                task_raw = m.group(2)
                # Remove trailing punctuation (periods, exclamation marks)
                task = task_raw.rstrip('.!')

                # Skip empty tasks (e.g., "I will ... let me think.")
                if not task.strip():
                    continue

                # Capitalize the first letter of the task
                task = task[0].upper() + task[1:]

                # Skip non-commitments: questions or phrases like 'I'll think about it', 'I'll be honest'
                if sentence.rstrip().endswith('?') or re.match(r'(think|be|try|see|consider|not|never|have to|let you know)\b', task, re.IGNORECASE):
                    continue

                # Split on ' and ' followed by a verb from the allowed list
                parts = re.split(r' and (?=(?:book|send|draft|check|update|write|call|email|share|prepare)\b)', task)

                for part in parts:
                    part_task = part[0].upper() + part[1:]
                    results.append({
                        "task": part_task,
                        "owner": speaker,
                        "quote": sentence.strip('"')
                    })

    return results


def find_accepted_requests(transcript: str) -> List[Dict[str, str]]:
    """Find accepted requests in a transcript.

    A request is considered accepted if:
    - It matches the pattern '<Name>, can/could/would you <task>?'
    - The next turn is by that same Name
    - The response starts with an accepted word (sure, yes, yeah, ok, okay, will do, of course, no problem)

    Returns a list of dicts with keys: task, owner, quote.
    """
    turns = split_turns(transcript)
    if not turns:
        return []

    results = []
    for i in range(len(turns) - 1):
        speaker, text = turns[i]

        m = re.search(r'([A-Z][a-z]+), (?:can|could|would) you (.+?)\?', text)
        if not m:
            # Try the pattern where the name is at the end: '(can|could|would) you <task>, <Name>?'
            m = re.search(r'(?:[Cc]an|[Cc]ould|[Ww]ould) you (.+?), ([A-Z][a-z]+)\?', text)

        if not m:
            continue

        # First pattern: '<Name>, can/could/would you <task>?' -> group 1 is name, group 2 is task
        # Second pattern: '(can|could|would) you <task>, <Name>?' -> group 1 is task, group 2 is name
        if m.group(1).startswith(('A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z')) and not m.group(1).lower().startswith(('can', 'could', 'would')):
            name = m.group(1)
            task = m.group(2)
        else:
            name = m.group(2)
            task = m.group(1)
        
        # Capitalize the first letter of the task
        task = task[0].upper() + task[1:]
        
        next_speaker, response = turns[i + 1]
        
        if next_speaker != name:
            continue
        
        response_clean = response.lower().strip(' "')
        if re.match(r'(sure|yes|yeah|ok|okay|will do|of course|no problem)\b', response_clean):
            results.append({
                "task": task,
                "owner": name,
                "quote": text.strip()
            })

    return results


SHARED_VERBS = (
    "ask", "book", "buy", "call", "check", "contact", "draft", "email",
    "finish", "invite", "order", "prepare", "print", "publish", "send",
    "share", "tell", "update", "write"
)


def find_shared_commitments(transcript: str) -> List[Dict[str, str]]:
    """Find shared commitments (unassigned tasks) in a transcript.

    Matches sentences that:
    - Are not questions (do not end with '?')
    - Start with 'We'll', 'We will', or '(Somebody|Someone) (should|must|has to|needs to)'
    - Have a task starting with one of the shared verbs (ask, book, buy, etc.)

    Returns dicts with keys: task, owner ('Unassigned'), quote.
    """
    turns = split_turns(transcript)
    if not turns:
        return []

    results = []
    for speaker, text in turns:
        sentences = re.split(r'(?<=[.!?])\s+', text.strip())

        for sentence in sentences:
            if not sentence.strip():
                continue

            # Skip questions
            if sentence.rstrip().endswith('?'):
                continue

            m = re.match(r"(We'll|We will|(?:Somebody|Someone) (?:should|must|has to|needs to))\s+(.+)", sentence)
            if not m:
                continue

            task_raw = m.group(2).rstrip('.!').strip()
            if not task_raw:
                continue

            # Check if the first word is a shared verb
            first_word = task_raw.split()[0].lower()
            if first_word not in SHARED_VERBS:
                continue

            task = task_raw[0].upper() + task_raw[1:]
            results.append({
                "task": task,
                "owner": "Unassigned",
                "quote": sentence.strip('"')
            })

    return results


def find_assignments(transcript: str) -> List[Dict[str, str]]:
    """Find tasks assigned directly to someone in the transcript.

    Matches sentences like '<Name>, please <task>.' and '<Name> will <task>.'
    where Name is one of the speakers of the transcript.
    Tasks starting with 'be', 'not', or 'never' are skipped.

    Returns a list of dicts with keys: task, owner, quote.
    """
    turns = split_turns(transcript)
    names = {speaker for speaker, _ in turns}

    results = []
    for speaker, text in turns:
        # Pattern 1: '<Name>, please <task>.'
        m1 = re.match(r'^([A-Z][a-z]+), please (.+?)[.!]?$', text)
        if m1:
            name = m1.group(1)
            task_raw = m1.group(2)

            # Skip if name is not a speaker
            if name not in names:
                continue

            # Skip tasks starting with 'be', 'not', or 'never'
            if re.match(r'(be|not|never)\b', task_raw):
                continue

            task = task_raw[0].upper() + task_raw[1:]
            results.append({
                "task": task,
                "owner": name,
                "quote": text.strip()
            })

        # Pattern 2: '<Name> will <task>.'
        m2 = re.match(r'^([A-Z][a-z]+) will (.+?)[.!]?$', text)
        if m2:
            name = m2.group(1)
            task_raw = m2.group(2)

            # Skip if name is not a speaker
            if name not in names:
                continue

            # Skip tasks starting with 'be', 'not', or 'never'
            if re.match(r'(be|not|never)\b', task_raw):
                continue

            task = task_raw[0].upper() + task_raw[1:]
            results.append({
                "task": task,
                "owner": name,
                "quote": text.strip()
            })

    return results


def all_commitments(transcript: str) -> List[Dict[str, str]]:
    """Merge all commitment sources, deduplicate by (owner, lower-case task), and sort by quote position.

    Combines results from find_commitments, find_accepted_requests, find_assignments, and
    find_shared_commitments. Removes duplicates based on owner and the lowercase version of the task.
    Sorts the final list by the position of each quote in the original transcript.

    Returns a list of dicts with keys: task, owner, quote.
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


TIME_WORDS = 'the a an to for by of and on in at with it them you my next this week month today tomorrow monday tuesday wednesday thursday friday saturday sunday'.split()


def key_words(text: str) -> Set[str]:
    """Return the set of important lower-case words of text, excluding small words and time words."""
    tokens = set(re.findall(r"[a-z0-9']+", text.lower()))
    return tokens - set(TIME_WORDS)


def _normalize_quote(quote: str) -> str:
    """Normalize a quote for comparison: lower case, single spaces, without final punctuation and double quotes."""
    if not quote:
        return ''
    q = quote.lower().strip()
    q = re.sub(r'[."\'!?]', '', q)
    q = ' '.join(q.split())
    return q





def trim_task(task: str, names: Set[str]) -> str:
    words = [re.escape(name) for name in names] + ['you', 'so', 'since', 'because']
    return re.split(r',\s+(?:' + '|'.join(words) + r')\b', task, maxsplit=1, flags=re.IGNORECASE)[0].strip()


def add_missing_commitments(notes: "MeetingNotes", transcript: str) -> "MeetingNotes":
    """Add rule-found commitments that the model missed.

    Returns a copy of notes with rule-found items appended as ActionItem (deadline 'Not specified')
    unless an existing item covers the found commitment. An existing item covers c when:
      a) both normalised quotes are not empty and one contains the other, whoever owns the item;
      b) the item has the same owner and contains more than half of wanted key words;
      c) the item has another owner and contains all of wanted key words (and wanted is not empty).
    """
    from meeting_notes.models import MeetingNotes, ActionItem

    names = {speaker for speaker, _ in split_turns(transcript)}
    wanted_items = all_commitments(transcript)
    for c in wanted_items:
        c['task'] = trim_task(c['task'], names)
    notes_copy = notes.model_copy(deep=True)

    for c in wanted_items:
        wanted = key_words(c['task'])
        existing = notes_copy.action_items

        covered = False
        for a in existing:
            # Rule a: same owner, more than half of key words
            if a.owner.lower() == c['owner'].lower():
                if len(wanted & key_words(a.task)) * 2 > len(wanted):
                    covered = True
                    break

            # Rule b: different owner, one contains the other (normalised quotes)
            norm_c = _normalize_quote(c['quote'])
            norm_a = _normalize_quote(a.quote)
            if norm_c and norm_a and (norm_c in norm_a or norm_a in norm_c):
                covered = True
                break

            # Rule c: different owner, existing item contains all of wanted key words
            if a.owner.lower() != c['owner'].lower():
                if wanted and len(wanted & key_words(a.task)) == len(wanted):
                    covered = True
                    break

        if not covered:
            new_item = ActionItem(
                task=c['task'],
                owner=c['owner'],
                deadline='Not specified',
                quote=c['quote']
            )
            notes_copy.action_items.append(new_item)

    return notes_copy
