import re

CUES = ('maybe', 'should we', 'what if', 'how about', 'we could', 'perhaps')


def is_suggestion(text: str) -> bool:
    return any(c in text.lower() for c in CUES)


def is_deferral(text: str) -> bool:
    import re
    low = text.lower()
    pattern1 = r'\b(revisit|park it|come back to|undecided|disagree|disagreed)\b'
    pattern2 = r'\b(decide|decided|decision|discuss|talk|look at|pick|continue)\b.*\b(after|later|next)\b'
    return bool(re.search(pattern1, low)) or bool(re.search(pattern2, low))


def is_rejection(text: str) -> bool:
    import re
    pattern = r"\b(decided against|let's not|we won't|we will not|rejected|ruled out|no to)\b"
    return bool(re.search(pattern, text.lower()))


NOTHING_DECIDED = re.compile(r"\b(not|no|nothing|never|haven't|hasn't|didn't)(\s+\w+)?\s+(decide|decided|decision|agree|agreed)\b")
POSTPONED = re.compile(r'\b(decide|revisit|park it|come back to)\b')


SETTLED = (
    r"\b(?:we|we'll|we will|we're|we are|let's) (?:go|going|stick|sticking|stay|staying) with\b",
    r"\bwe(?:'ll| will)? keep (?!\w+ing\b)",
    r"\b(?:that's|that is) (?:settled|decided|final)\b",
    r"^(?:\w+, )?(?:so )?(?:the )?\w+(?: \w+)? it is[.!]?$",
)


def settles(low: str) -> bool:
    return (any(re.search(p, low) for p in SETTLED) and 
            not re.search(r'\b(?:if|unless|until|could|might|would|should|maybe|perhaps)\b', low) and 
            not low.endswith('?'))


def is_confirmed_decision(text: str) -> bool:
    import re
    low = text.lower().replace('\u2019', "'").strip()
    if 'decided against' in low:
        return False
    pattern = r"\b(agreed|decided|let's go with|approved|final call|signed off)\b|\bdecision:"
    result = bool(re.search(pattern, low))
    return result or settles(low)


def classify_statement(text: str) -> str:
    if is_rejection(text):
        return 'rejected'
    low = text.lower()
    if NOTHING_DECIDED.search(low):
        return 'deferred'
    if is_confirmed_decision(text) and not is_suggestion(text) and not POSTPONED.search(low):
        return 'decision'
    if is_deferral(text):
        return 'deferred'
    if is_suggestion(text):
        return 'suggestion'
    return 'other'


def is_unclear(d: object) -> bool:
    quote = d.quote.strip()
    if not quote:
        return False
    if quote.endswith('?'):
        return False
    lower_quote = quote.lower()
    personal_words = ('i\'ll', 'i will', 'i can', 'can you', 'could you', 'please')
    if any(word in lower_quote for word in personal_words):
        return False
    return classify_statement(quote) == 'other'


def filter_decisions(decisions) -> tuple[list, list]:
    kept, removed = [], []
    for d in decisions:
        source = d.quote if d.quote else d.text
        if classify_statement(source) == 'decision' or is_unclear(d):
            kept.append(d)
        else:
            removed.append(d)
    return kept, removed


def undecided_questions(removed) -> list:
    from meeting_notes.models import OpenQuestion
    return [OpenQuestion(text=f'Undecided: {d.text}', quote=d.quote) for d in removed if classify_statement(d.quote or d.text) in ('suggestion', 'deferred')]


GROUP = r"(?:^|, |and |so )we(?:'ve| have)? (?:all )?(?:agreed|decided) (?:to|that|on|against)\b|\bapproved by\b|\bdecision:"
COMMON = {'agreed', 'decided', 'approved', 'decision', 'settled', 'final', 'stick', 'stay', 'keep', 'going', 'with', 'that', 'this', 'then', 'good', 'okay', 'have', 'will', 'from', 'right', 'fine', 'need', 'them', 'they'}


def missed_decisions(notes: object, transcript: str) -> list[str]:
    from meeting_notes.speakers import split_turns
    listed = ' '.join(d.text + ' ' + d.quote for d in notes.decisions).lower() if notes.decisions else ''
    found = []
    
    for speaker, text in split_turns(transcript):
        for sentence in re.split(r'(?<=[.!?])\s+', text.strip()):
            low = sentence.lower().replace('\u2019', "'")
            
            if classify_statement(sentence) != 'decision':
                continue
            
            if not any(re.search(p, low) for p in (*SETTLED, GROUP)):
                continue
            
            words = [w for w in re.findall(r'[a-z0-9]{4,}', low) if w not in COMMON]
            
            if not words or any(w in listed for w in words):
                continue
            
            found.append(sentence)
    
    return found[:3]
