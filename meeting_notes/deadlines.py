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
