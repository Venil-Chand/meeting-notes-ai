import re


def normalize_deadline(text: str | None) -> str:
    if text is None or not text.strip():
        return "Not specified"
    
    t = ' '.join(text.split()).rstrip('.')
    t = re.sub(r'^by\s+', '', t, flags=re.I)
    return t
