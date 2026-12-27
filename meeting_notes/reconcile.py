import re
from typing import List, Set

from meeting_notes.models import ActionItem, Decision, OpenQuestion, MeetingNotes
from meeting_notes.questions import norm
from meeting_notes.commitments import key_words


def reconcile_notes(notes: MeetingNotes, transcript: str) -> MeetingNotes:
    """
    Reconcile action items by applying corrections, reassignments, withdrawals, and deduplication.

    Order of operations:
    1. Apply corrections (e.g., "I meant A, not B")
    2. Apply reassignments (e.g., "Sam will take X instead")
    3. Remove withdrawn items (e.g., "never mind the room")
    4. Deduplicate action items
    5. Deduplicate decisions and open questions

    Returns a new MeetingNotes instance with reconciled data.
    """
    from meeting_notes.questions import norm

    def task_key(task: str) -> tuple:
        words = re.findall(r'\w+', task.lower())
        return tuple(w for w in words if w not in ('a', 'an', 'the'))

    seen = set()
    result = []

    for item in notes.action_items:
        key = (item.owner.lower(), task_key(item.task))
        if key not in seen:
            seen.add(key)
            kept = item.model_copy(deep=False)
            result.append(kept)

            # Merge details from duplicates into the kept item
            for dup in notes.action_items:
                if dup is item:
                    continue

                dup_key = (dup.owner.lower(), task_key(dup.task))
                if key == dup_key:
                    # Only merge if kept item lacks deadline or quote
                    if kept.deadline == 'Not specified' and dup.deadline != 'Not specified':
                        kept.deadline = dup.deadline
                    if kept.quote == '' and dup.quote != '':
                        kept.quote = dup.quote

    items = result

    items = apply_corrections(items, transcript)
    items = apply_reassignments(items, transcript)
    items = remove_withdrawn(items, transcript)
    items = dedupe_action_items(items)

    return notes.model_copy(update={'action_items': items})


def dedupe_action_items(items: List[ActionItem]) -> List[ActionItem]:
    """
    Deduplicate action items.

    Two items are considered duplicates if:
    - Their owners are equal (case-insensitive)
    - Their tasks are equal when ignoring case, punctuation, and the words 'a', 'an', 'the'

    The first item encountered is kept in its original order.
    When a duplicate is found for a kept item, if the kept item has:
    - deadline == 'Not specified' and the duplicate has a non-empty deadline -> use the duplicate's deadline
    - quote == '' and the duplicate has a non-empty quote -> use the duplicate's quote
    """
    from meeting_notes.questions import norm

    def task_key(task: str) -> tuple:
        words = re.findall(r'\w+', task.lower())
        return tuple(w for w in words if w not in ('a', 'an', 'the'))

    seen = set()
    result = []

    for item in items:
        key = (item.owner.lower(), task_key(item.task))
        if key not in seen:
            seen.add(key)
            kept = item.model_copy(deep=False)
            result.append(kept)

            # Merge details from duplicates into the kept item
            for dup in items:
                if dup is item:
                    continue

                dup_key = (dup.owner.lower(), task_key(dup.task))
                if key == dup_key:
                    # Only merge if kept item lacks deadline or quote
                    if kept.deadline == 'Not specified' and dup.deadline != 'Not specified':
                        kept.deadline = dup.deadline
                    if kept.quote == '' and dup.quote != '':
                        kept.quote = dup.quote

    return result


def dedupe_notes(notes: MeetingNotes) -> MeetingNotes:
    """
    Deduplicate decisions and open questions.

    Two items are considered duplicates if their normalized text is equal.
    Normalization removes punctuation, collapses spaces, and lowercases.
    The first item encountered (in original order) is kept.

    Returns a new MeetingNotes instance with deduplicated lists.
    """
    def dedupe_list(items: List[Decision | OpenQuestion]) -> List[Decision | OpenQuestion]:
        seen = set()
        result = []
        for item in items:
            key = norm(item.text)
            if key not in seen:
                seen.add(key)
                result.append(item.model_copy(deep=False))
        return result

    decisions = dedupe_list(notes.decisions)
    open_questions = dedupe_list(notes.open_questions)

    return notes.model_copy(update={
        'decisions': decisions,
        'open_questions': open_questions
    })


def apply_corrections(items: List[ActionItem], transcript: str) -> List[ActionItem]:
    """
    Apply corrections from the transcript to action items.
    
    For each sentence 'I meant (the) A, not (the) B', replace B with A (case-insensitive)
    in tasks that contain B; returns new items.
    """
    pattern = r'I meant (?:the )?([^,.]+?),? not (?:the )?([^,.]+)'
    
    # Build a list of corrections to apply, avoiding multiple passes over the same item
    corrections = []
    for match in re.finditer(pattern, transcript, flags=re.I):
        a = match.group(1).strip()
        b = match.group(2).strip()
        corrections.append((a, b))
    
    # Apply all corrections to each item exactly once
    new_items = []
    for item in items:
        task = item.task
        for a, b in corrections:
            if re.search(re.escape(b), task, flags=re.I):
                task = re.sub(re.escape(b), a, task, flags=re.I)
        new_items.append(item.model_copy(deep=False))
        new_items[-1].task = task
    
    return new_items


def best_matches(items: List[ActionItem], text: str) -> List[int]:
    """
    Return the positions of items whose task shares the most key words with text.
    
    Returns [] unless they share more than half of the key words of text.
    """
    wanted = key_words(text)
    counts = [len(wanted & key_words(i.task)) for i in items]
    best = max(counts, default=0)
    if best * 2 <= len(wanted):
        return []
    return [n for n, c in enumerate(counts) if c == best]


def apply_reassignments(items: List[ActionItem], transcript: str) -> List[ActionItem]:
    """
    Apply owner reassignments from the transcript.

    For '<Name> will take (over) (the) X instead' or '<Name> will do (the) X instead',
    the best matches of X get the owner Name; returns new items, all others unchanged.

    Also handles '<Name>, can you take (the) X instead?' followed by a turn by Name that
    starts with sure, yes, ok or of course: only the best matches of X get the owner Name.

    Also handles 'I'll take over X' or 'I will take over X': the best matches of X get the
    speaker as owner; items whose quote is this sentence (or part of it) are dropped.
    """
    from meeting_notes.speakers import split_turns

    TAKE_OVER = r"\bI(?:'ll| will) take over (?:the |your |his |her |their )?(.+?)(?: task| job| work| part)?(?= from | instead| by | before |[,.!]|$)"

    def take_overs(items: List[ActionItem], transcript: str) -> List[ActionItem]:
        items = [i.model_copy() for i in items]

        for speaker, text in split_turns(transcript):
            for sentence in re.split(r'(?<=[.!?])\s+', text):
                m = re.search(TAKE_OVER, sentence.replace('\u2019', "'"))
                if m is None:
                    continue

                same = [i for i in items if i.quote.strip() and (i.quote.strip() in sentence or sentence in i.quote)]
                older = [i for i in items if i not in same]
                best = best_matches(older, m.group(1))
                for n in best:
                    older[n].owner = speaker
                if best:
                    items = older

        return items

    items = [i.model_copy() for i in items]

    # Handle "will take/do ... instead" pattern
    pattern1 = r'([A-Z][a-z]+) will (?:take|do)(?: over)? (?:the )?(.+?) instead'

    for m in re.finditer(pattern1, transcript):
        owner_name = m.group(1)
        task_text = m.group(2)

        for n in best_matches(items, task_text):
            items[n].owner = owner_name

    # Handle "can you take ... instead?" followed by confirmation
    pattern2 = r'(\w+), can you take (?:the )?(.+?) instead\?'

    turns = split_turns(transcript)
    for i in range(len(turns)):
        speaker, text = turns[i]
        m = re.search(pattern2, text)

        if not m:
            continue

        potential_owner = m.group(1)
        task_text = m.group(2)

        # Check next turn for confirmation from the same person
        if i + 1 < len(turns):
            next_speaker, next_text = turns[i + 1]

            if next_speaker == potential_owner:
                confirmation = re.match(r'(sure|yes|ok|okay|of course)\b', next_text.lower())
                if confirmation:
                    for n in best_matches(items, task_text):
                        items[n].owner = potential_owner

    return take_overs(items, transcript)


def remove_withdrawn(items: List[ActionItem], transcript: str) -> List[ActionItem]:
    """
    Remove action items that were withdrawn in the transcript.

    Matches phrases like 'never mind (about) (the) X', 'forget (about) (the) X' or
    'no need to X' where X ends at a comma, full stop or 'after all'.
    Also handles 'scratch that' which withdraws the item whose quote is the sentence
    directly before 'scratch that' in the same turn.
    """
    from meeting_notes.speakers import split_turns

    pattern = r'(?:never mind(?: about)?|forget(?: about)?|no need to)\s+(?:the\s+)?(.+?)(?:,|\.|\s+after all|$)'

    gone = set()
    for m in re.finditer(pattern, transcript, flags=re.IGNORECASE | re.MULTILINE):
        text = m.group(1)
        matches = best_matches(items, text)
        gone.update(matches)

    # Handle 'scratch that' withdrawals
    for speaker, turn_text in split_turns(transcript):
        if 'scratch that' not in turn_text.lower():
            continue

        pos = turn_text.lower().find('scratch that')
        before = turn_text[:pos].rstrip()

        if before:
            # Split into sentences and take the last one
            sentences = re.split(r'(?<=[.!?])\s+', before)
            last_sentence = sentences[-1]

            # Drop items whose quote equals this sentence (case-insensitive)
            for item in items:
                if item.quote.lower() == last_sentence.lower():
                    gone.add(items.index(item))

    return [i for n, i in enumerate(items) if n not in gone]
