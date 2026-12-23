import re
from meeting_notes.labels import clean_line, looks_like_name


def clean_speaker(label: str) -> str:
    """Clean a speaker label by removing roles and normalising case.

    Args:
        label: The raw speaker label (e.g., "ALEX", "Priya (Finance)", "  Dr. Lee ").

    Returns:
        A cleaned label with trailing role removed, stripped of whitespace,
        and all-caps names converted to title case. Mixed-case names are left unchanged.
    """
    # Remove trailing role in parentheses
    label = re.sub(r'\s*\(.*?\)\s*$', '', label).strip()

    # Convert all-caps to title case
    if label.isupper():
        label = label.title()

    return label


def split_turns(text: str) -> list[tuple[str, str]]:
    """Split a transcript into (speaker, text) tuples.

    Args:
        text: The transcript text to split.

    Returns:
        A list of (speaker, text) tuples for each non-empty line that has 'Name:' before its first colon.
        Both parts are stripped. Returns an empty list for empty text.
    """
    if not text.strip():
        return []

    result = []
    current_speaker = None
    current_text = None

    for line in text.splitlines():
        if not line.strip():
            continue

        line = clean_line(line)

        if ':' not in line:
            if current_speaker is not None:
                current_text += ' ' + line.strip()
            continue

        speaker, sep, rest = line.partition(':')

        if sep and speaker.strip():
            if looks_like_name(speaker.strip()):
                if current_speaker is not None:
                    result.append((current_speaker, current_text))

                current_speaker = clean_speaker(speaker.strip())
                current_text = rest.strip()
            else:
                if current_speaker is not None:
                    current_text += ' ' + line.strip()

    if current_speaker is not None:
        result.append((current_speaker, current_text))

    # Strip leading/trailing whitespace from accumulated words for each turn
    cleaned_result = [(name, words.strip()) for name, words in result]
    return cleaned_result


def speaker_names(text: str) -> list[str]:
    """Return distinct speakers in order of first appearance.

    Args:
        text: The transcript text to analyze.

    Returns:
        A list of unique speaker names in the order they first appeared.
    """
    return list(dict.fromkeys(s for s, _ in split_turns(text)))
