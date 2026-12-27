import re
from meeting_notes.labels import clean_line, looks_like_name


def clean_speaker(label: str) -> str:
    """Normalize a speaker label."""
    label = re.sub(r'\s*\(.*?\)\s*$', '', label).strip()
    if label.isupper():
        label = label.title()
    return label


def split_turns(text: str) -> list[tuple[str, str]]:
    """Split a transcript into (speaker, text) tuples."""
    if not text:
        return []

    result = []
    for line in text.splitlines():
        line = clean_line(line)
        if not line.strip():
            continue

        if ':' not in line:
            if result:
                last_speaker, last_text = result[-1]
                result[-1] = (last_speaker, last_text + ' ' + line.strip())
            # else: skip empty lines at start
        else:
            speaker, sep, rest = line.partition(':')
            if sep and looks_like_name(speaker):
                result.append((clean_speaker(speaker), rest.strip()))
            else:
                if result:
                    last_speaker, last_text = result[-1]
                    result[-1] = (last_speaker, last_text + ' ' + line.strip())

    return [(name, words.strip()) for name, words in result]


def new_function(order):
    return order.name
