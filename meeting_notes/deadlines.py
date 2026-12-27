import re

NAMES = {
    "january", "february", "march", "april", "may", "june", "july", "august",
    "september", "october", "november", "december",
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"
}


def normalize_deadline(text: str | None) -> str:
    if text is None or not text.strip():
        return "Not specified"
    
    t = ' '.join(text.split()).rstrip('.')
    t = re.sub(r'^by\s+', '', t, flags=re.I)
    
    words = t.split()
    result = []
    for w in words:
        if w.lower() in NAMES:
            result.append(w.capitalize())
        else:
            result.append(w)
    
    return ' '.join(result)


def is_explicit_date(text: str) -> bool:
    MONTHS = r'january|february|march|april|may|june|july|august|september|october|november|december'
    DAY = r'\d{1,2}(st|nd|rd|th)?'
    PATTERNS = [
        r'^' + DAY + r' (' + MONTHS + r')( \d{4})?$',
        r'^(' + MONTHS + ') ' + DAY + r'(, \d{4})?$',
        r'^\d{4}-\d{2}-\d{2}$'
    ]
    return any(re.match(p, text.strip(), re.IGNORECASE) for p in PATTERNS)


def resolve_deadline(deadline: str, transcript: str) -> str:
    if deadline.lower() == "not specified":
        return "Not specified"

    m = re.search(
        re.escape(deadline) + r"(?:, (?:that's|which is|i\.e\.) |\s*\()([^.)]+)",
        transcript,
        re.I
    )
    
    if m and is_explicit_date(m.group(1).strip()):
        return f'{deadline} ({m.group(1).strip()})'
    
    return deadline
