import re

CUES = ('maybe', 'should we', 'what if', 'how about', 'we could', 'perhaps')


def is_suggestion(text: str) -> bool:
    return any(c in text.lower() for c in CUES)


def is_deferral(text: str) -> bool:
    low = text.lower()
    # Check for explicit deferral phrases like "didn't decide", "no decision", etc.
    negation_phrases = (
        r'didn\'t\s+decide',
        r'no\s+decision',
        r'haven\'t\s+agreed',
        r'not\s+decided',
        r'still\s+open',
    )
    if any(re.search(p, low) for p in negation_phrases):
        return True
    
    # Check for future-oriented deferral phrases
    part1 = bool(re.search(r'decid\w*|decision', low) and re.search(r'\b(after|later|next)\b', low))
    part2 = any(c in low for c in ('revisit', 'park it', 'come back to', 'next week', 'next meeting'))
    return part1 or part2


def is_rejection(text: str) -> bool:
    low = text.lower()
    phrases = (
        'decided against',
        "let's not",
        "we won't",
        'rejected',
        'ruled out',
        'no to'
    )
    # Check for "we will not" pattern in addition to existing phrases
    if 'we will not' in low:
        return True
    return any(p in low for p in phrases)


def is_confirmed_decision(text: str) -> bool:
    low = text.lower()
    if 'decided against' in low:
        return False
    return any(c in low for c in ('agreed', 'decided', "let's go with", 'decision:', 'approved', 'final call', 'signed off'))


def classify_statement(text: str) -> str:
    if is_rejection(text):
        return 'rejected'
    if is_deferral(text):
        return 'deferred'
    if is_suggestion(text):
        return 'suggestion'
    if is_confirmed_decision(text):
        return 'decision'
    return 'other'


def filter_decisions(decisions) -> tuple[list, list]:
    kept, removed = [], []
    for d in decisions:
        quote = getattr(d, 'quote', '') or getattr(d, 'text', '')
        if classify_statement(quote) == 'decision':
            kept.append(d)
        else:
            removed.append(d)
    return kept, removed


def undecided_questions(removed) -> list:
    from meeting_notes.models import OpenQuestion
    return [OpenQuestion(text=f'Undecided: {d.text}', quote=d.quote) for d in removed if classify_statement(d.quote or d.text) in ('suggestion', 'deferred')]
