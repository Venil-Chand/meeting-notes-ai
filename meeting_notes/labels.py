import re


TIME = r'[\[(]?\d{1,2}(?::\d{2}){1,2}(?: ?[AaPp][Mm])?[\])]?'  # 10:02, [00:01:23] or (10:02 AM)


def looks_like_name(label: str) -> bool:
    """Check if a label looks like a name (one word or 2-4 words with capitals/digits/small words)."""
    words = re.sub(r'\(.*?\)', '', label).split()

    if not any(c.isalpha() for c in label):
        return False

    if len(words) not in (1, 2, 3, 4):
        return False

    if len(words) == 1:
        return True

    small = ('van', 'von', 'der', 'den', 'de', 'da', 'la', 'bin', 'al')
    return all(w[0].isupper() or w[0].isdigit() or w in small for w in words)


def clean_line(line: str) -> str:
    """Clean a line by removing time stamps directly before or after speaker names.

    Args:
        line: The raw transcript line.

    Returns:
        The cleaned line with time removed if it's adjacent to a speaker name.
    """
    text = line.strip()

    m = re.match(rf'([^:]+?)\s+{TIME}\s*:\s*(.*)$', text)
    if m and looks_like_name(m[1]):
        return f'{m[1]}: {m[2]}'

    rest = re.sub(rf'^{TIME}[\s-]*', '', text)
    if ':' in rest and looks_like_name(rest.split(':')[0]):
        return rest

    return text
