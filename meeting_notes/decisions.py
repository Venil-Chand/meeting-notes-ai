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
    
    low = text.lower()
    # Step 2: Check for negation patterns indicating deferral
    if re.search(r"\b(not|no|nothing|never|haven't|hasn't|didn't)(\s+\w+)?\s+(decide|decided|decision|agree|agreed)\b", low):
        return 'deferred'
    
    # Step 3: Check for confirmed decision without deferral intent
    if is_confirmed_decision(text) and not is_suggestion(text) and not re.search(r'\b(decide|revisit|park it|come back to)\b', low):
        return 'decision'
    
    if is_deferral(text):
        return 'deferred'
    
    if is_suggestion(text):
        return 'suggestion'
    
    return 'other'


def is_unclear(d) -> bool:
    quote = d.quote.strip()
    # Empty quote gives False (never fall back to d.text)
    if not quote:
        return False
    # Quote ending with '?' gives False
    if quote.endswith('?'):
        return False
    # Lower-cased quote containing personal commitments or requests
    lower_quote = quote.lower()
    personal_phrases = ('i\'ll', 'i will', 'i can', 'can you', 'could you', 'please')
    if any(p in lower_quote for p in personal_phrases):
        return False
    # Otherwise, result is classify_statement(quote) == 'other'
    return classify_statement(quote) == 'other'


def filter_decisions(decisions) -> tuple[list, list]:
    kept, removed = [], []
    for d in decisions:
        if classify_statement(d.quote or d.text) == 'decision':
            kept.append(d)
        elif is_unclear(d):
            kept.append(d)
        else:
            removed.append(d)
    return kept, removed


def undecided_questions(removed) -> list:
    from meeting_notes.models import OpenQuestion
    return [OpenQuestion(text=f'Undecided: {d.text}', quote=d.quote) for d in removed if classify_statement(d.quote or d.text) in ('suggestion', 'deferred')]
