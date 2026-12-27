import re

from meeting_notes.models import MeetingNotes, ActionItem, Decision, OpenQuestion
from meeting_notes.commitments import key_words
from meeting_notes.quotes import normalize_for_match


def format_turns(turns):
    """Format turns into 'Speaker: text' lines joined by newlines."""
    return '\n'.join(f'{s}: {t}' if s else t for s, t in turns)


def chunk_turns(turns, max_chars, overlap=0):
    """Split turns into chunks that fit within max_chars.

    Turn size is calculated as len(speaker) + 2 + len(text) + 1.
    Chunks are split at turn boundaries only.
    Each new chunk starts with the last `overlap` turns of the previous chunk.
    """
    from meeting_notes.models import MeetingNotes, ActionItem, Decision, OpenQuestion

    chunks, cur, size = [], [], 0

    for turn in turns:
        s, t = turn

        # Expand long turns into multiple pieces first if needed
        if len(s) + len(t) + 3 > max_chars:
            parts = split_long_turn(s, t, max_chars - len(s) - 3)
            # parts is a list of (speaker, text) pairs
            for part in parts:
                s_part, t_part = part
                n = len(s_part) + 2 + len(t_part) + 1

                if cur and size + n > max_chars:
                    chunks.append(cur)
                    cur = cur[-overlap:] if overlap else []
                    size = sum(len(s2) + 2 + len(t2) + 1 for s2, t2 in cur)

                cur.append((s_part, t_part))
                size += n
        else:
            n = len(s) + 2 + len(t) + 1

            if cur and size + n > max_chars:
                chunks.append(cur)
                cur = cur[-overlap:] if overlap else []
                size = sum(len(s2) + 2 + len(t2) + 1 for s2, t2 in cur)

            cur.append(turn)
            size += n

    if cur:
        chunks.append(cur)

    return chunks


def split_long_turn(speaker, text, max_chars):
    """Split a long turn into pieces that fit within max_chars.

    Pieces are whole sentences joined by spaces whose length stays within max_chars.
    A single longer sentence is its own piece.
    """
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    pieces, piece = [], ''

    for s in sentences:
        if piece and len(piece) + 1 + len(s) > max_chars:
            pieces.append(piece)
            piece = s
        else:
            piece = f'{piece} {s}' if piece else s

    if piece:
        pieces.append(piece)

    return [(speaker, p) for p in pieces]


def merge_notes(parts):
    """Merge a list of MeetingNotes objects.

    Joins non-empty summaries with a space, concatenates the lists, then removes duplicates.
    Returns an empty MeetingNotes if parts is empty.
    """
    from meeting_notes.reconcile import dedupe_action_items, dedupe_notes

    summary = ' '.join(p.summary for p in parts if p.summary)
    decisions = [d for p in parts for d in p.decisions]
    action_items = [ai for p in parts for ai in p.action_items]
    open_questions = [q for p in parts for q in p.open_questions]

    merged = MeetingNotes(
        summary=summary,
        decisions=decisions,
        action_items=action_items,
        open_questions=open_questions
    )

    items = dedupe_action_items(action_items)
    return dedupe_notes(merged.model_copy(update={'action_items': items}))


def from_shared(entry, shared):
    """Check if an entry's quote stands in the shared text.

    Returns True when the normalized quote is not empty and stands in the normalized shared text.
    """
    quote = normalize_for_match(entry.quote)
    return bool(quote) and quote in normalize_for_match(shared)


def entry_words(entry):
    """Get key words from an entry's task or text.

    Uses entry.task for action items, entry.text for decisions and questions.
    """
    if hasattr(entry, 'task'):
        return key_words(entry.task)
    return key_words(entry.text)


def drop_repeated(part: MeetingNotes, previous: MeetingNotes, shared: str) -> MeetingNotes:
    """Remove entries from part that are repeated in previous.

    An entry is repeated when its quote stands in shared and more than half of its key words
    are also in an earlier entry's key words (from the same list).
    """
    part = part.model_copy(deep=True)

    for name in ('decisions', 'action_items', 'open_questions'):
        earlier = []
        prev_list = getattr(previous, name)
        for e in prev_list:
            if from_shared(e, shared):
                earlier.append(entry_words(e))

        part_list = getattr(part, name)
        filtered = []
        for entry in part_list:
            if not from_shared(entry, shared):
                filtered.append(entry)
                continue

            words = entry_words(entry)
            is_repeated = False
            for e in earlier:
                if len(words & e) * 2 > len(words):
                    is_repeated = True
                    break

            if not is_repeated:
                filtered.append(entry)

        setattr(part, name, filtered)

    return part
