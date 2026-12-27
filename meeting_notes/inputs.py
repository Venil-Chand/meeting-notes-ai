from meeting_notes.speakers import split_turns


def decode_upload(data: bytes) -> str:
    """Decode uploaded bytes as UTF-8, handling BOM and normalizing line endings."""
    if data[:2] in (b'\xff\xfe', b'\xfe\xff'):
        raise ValueError('This file is UTF-16. In Notepad choose Save as and pick UTF-8.')

    try:
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError:
        raise ValueError('This file is not UTF-8 text. Save it as UTF-8 and try again.')

    text = text.replace('\r\n', '\n').replace('\r', '\n')
    return text


MAX_CHARS = 200_000


def validate_transcript(text: str) -> str:
    """Validate and normalize transcript text."""
    if '\x00' in text:
        raise ValueError('This looks like a binary file, not a text transcript.')

    if len(text) > MAX_CHARS:
        raise ValueError(f'Transcripts are limited to {MAX_CHARS:,} characters.')
    
    text = text.replace('\r\n', '\n').replace('\r', '\n').strip()
    text = text.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    if not text:
        raise ValueError('Paste or upload a transcript first.')
    
    def plain_lines(text: str) -> str:
        """Merge consecutive turns of the same speaker into single lines."""
        parts = []
        for name, words in split_turns(text):
            if parts and parts[-1][0] == name:
                parts[-1] = (name, parts[-1][1] + ' ' + words)
            else:
                parts.append((name, words))
        return '\n'.join(f'{name}: {words}' for name, words in parts)

    if '-->' in text:
        return plain_lines(text) or text
    
    return text


def count(n: int, word: str) -> str:
    """Return singular or plural form of a word."""
    return f'{n} {word}' if n == 1 else f'{n} {word}s'


def transcript_stats(text: str) -> dict[str, int]:
    """Count words, lines and speakers in the transcript."""
    turns = split_turns(text)
    words_with_turns = sum(len(t.split()) for _, t in turns)
    words_without_turns = len(text.split())
    words = words_with_turns if words_with_turns > 0 else words_without_turns
    
    lines = sum(1 for line in text.splitlines() if line.strip())
    speakers = len({s for s, _ in turns})
    return {"words": words, "lines": lines, "speakers": speakers}


def describe_transcript(text: str) -> str:
    """Return a summary string of the transcript stats."""
    stats = transcript_stats(text)
    msg = f"Transcript ready: {count(stats['words'], 'word')}, {count(stats['lines'], 'line')}, {count(stats['speakers'], 'speaker')}."
    if stats['words'] > 0 and stats['speakers'] == 0:
        msg += " No speaker names were found, so tasks may stay unassigned."
    return msg
