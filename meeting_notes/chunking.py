import re
from typing import List

from meeting_notes.models import ActionItem, Decision, MeetingNotes, OpenQuestion


def format_turns(turns: list[tuple[str, str]]) -> str:
    return '\n'.join(f'{s}: {t}' if s else t for s, t in turns)


def chunk_turns(turns: list[tuple[str, str]], max_chars: int, overlap: int = 0) -> list[list[tuple[str, str]]]:
    chunks, cur, size = [], [], 0
    expanded_turns = []
    for turn in turns:
        s, t = turn
        if len(s) + len(t) + 3 > max_chars:
            parts = split_long_turn(s, t, max_chars - len(s) - 3)
            expanded_turns.extend(parts)
        else:
            expanded_turns.append(turn)

    for turn in expanded_turns:
        s, t = turn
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


def merge_notes(parts: List[MeetingNotes]) -> MeetingNotes:
    """Merge multiple MeetingNotes objects into one.

    Joins non-empty summaries with a space, concatenates the lists, then removes duplicates.
    Returns an empty MeetingNotes if no parts are provided or all summaries are empty.
    """
    # Join summaries with spaces, skipping empty ones
    summary = ' '.join(p.summary for p in parts if p.summary)
    
    # Concatenate action_items
    items: List[ActionItem] = []
    for p in parts:
        items.extend(p.action_items)
    
    # Concatenate decisions
    decisions: List[Decision] = []
    for p in parts:
        decisions.extend(p.decisions)
    
    # Concatenate open_questions
    questions: List[OpenQuestion] = []
    for p in parts:
        questions.extend(p.open_questions)
    
    # Build merged notes with concatenated lists
    merged = MeetingNotes(
        summary=summary,
        action_items=items,
        decisions=decisions,
        open_questions=questions
    )
    
    # Deduplicate action items by owner and task similarity
    from meeting_notes.reconcile import dedupe_action_items
    items = dedupe_action_items(items)
    
    # Update merged with deduplicated action items
    merged = merged.model_copy(update={'action_items': items})
    
    # Deduplicate decisions and open questions
    from meeting_notes.reconcile import dedupe_notes
    return dedupe_notes(merged)


def split_long_turn(speaker: str, text: str, max_chars: int) -> list[tuple[str, str]]:
    """Split a long turn into pieces that fit within max_chars.

    Splits on sentence boundaries (periods, exclamation marks, question marks).
    Joins sentences with spaces until adding the next sentence would exceed max_chars.
    Returns a list of (speaker, piece) tuples.
    """
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    pieces: List[str] = []
    piece: str = ''
    
    for s in sentences:
        if piece and len(piece) + 1 + len(s) > max_chars:
            pieces.append(piece)
            piece = s
        else:
            piece = f'{piece} {s}' if piece else s
    
    if piece:
        pieces.append(piece)
    
    return [(speaker, p) for p in pieces]
