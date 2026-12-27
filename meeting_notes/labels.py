import re


def looks_like_name(label: str) -> bool:
    """Check if a label before a colon looks like a speaker name."""
    words = re.sub(r'\(.*?\)', '', label).split()

    if not any(c.isalpha() for c in label):
        return False

    small = ('van', 'von', 'der', 'den', 'de', 'da', 'la', 'bin', 'al')

    if len(words) == 1:
        return True

    if len(words) not in (2, 3, 4):
        return False

    return all(w[0].isupper() or w[0].isdigit() or w in small for w in words)


TIME = r'[\[(]?\d{1,2}(?::\d{2}){1,2}(?: ?[AaPp][Mm])?[\])]?'


def without_marks(text: str) -> str:
    """Remove speaker marks from text."""
    if re.fullmatch(r'[0-9a-f-]{36}/\S+', text):
        return ''

    text = re.sub(r'^<v ([^>]+)>\s*', r'\1: ', text)
    text = text.replace('</v>', '')

    text = re.sub(r'^\*\*([^*:]+)(?::\*\*|\*\*:)\s*', r'\1: ', text)

    text = re.sub(rf'^\[([^\]]+)\](?=\s+{TIME}$)', r'\1', text)

    return text


def clean_line(line: str) -> str:
    """Remove time stamps directly before or after speaker names."""
    text = without_marks(line.strip()).strip()

    if '-->' in text or text.isdigit():
        return ''

    m = re.match(rf'([^:]+?)\s+{TIME}$', text)
    if m and looks_like_name(m[1]):
        return f'{m[1]}:'

    m = re.match(rf'([^:]+?)\s+{TIME}\s*:\s*(.*)$', text)
    if m and looks_like_name(m[1]):
        return f'{m[1]}: {m[2]}'

    rest = re.sub(rf'^{TIME}[\s-]*', '', text)
    if ':' in rest and looks_like_name(rest.split(':')[0]):
        return rest

    return text
