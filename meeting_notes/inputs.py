MAX_CHARS = 200_000


def decode_upload(data: bytes) -> str:
    """Decode uploaded bytes as UTF-8 with optional BOM and normalise line endings."""
    try:
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError:
        raise ValueError('This file is not UTF-8 text. Save it as UTF-8 and try again.')

    text = text.replace('\r\n', '\n').replace('\r', '\n')
    return text


def validate_transcript(text: str) -> str:
    """Validate and normalise transcript text."""
    if '\x00' in text:
        raise ValueError('This looks like a binary file, not a text transcript.')
    
    if len(text) > MAX_CHARS:
        raise ValueError(f'Transcripts are limited to {MAX_CHARS:,} characters.')
    
    text = text.replace('\r\n', '\n').replace('\r', '\n').strip()
    if not text:
        raise ValueError('Paste or upload a transcript first.')
    return text


def transcript_stats(text: str) -> dict[str, int]:
    """Return word count, line count and speaker count for the given transcript."""
    from meeting_notes.speakers import split_turns
    
    turns = split_turns(text)
    words_with_speakers = sum(len(t.split()) for _, t in turns)
    lines = sum(1 for line in text.splitlines() if line.strip())
    speakers = len({s for s, _ in turns})
    
    # If no speakers found, count words in the raw text instead of turn texts
    words_without_speakers = len(text.split()) if speakers == 0 else words_with_speakers
    
    return {"words": words_without_speakers, "lines": lines, "speakers": speakers}


def describe_transcript(text: str) -> str:
    """Return a summary string for the given transcript."""
    stats = transcript_stats(text)
    if stats['words'] > 0 and stats['speakers'] == 0:
        return f"Transcript ready: {stats['words']} words, {stats['lines']} lines, {stats['speakers']} speakers. No speaker names were found, so tasks may stay unassigned."
    return f"Transcript ready: {stats['words']} words, {stats['lines']} lines, {stats['speakers']} speakers."


def preview(text: str, limit: int = 300) -> str:
    """Return text unchanged if short; otherwise cut at word boundary and show count."""
    if len(text) <= limit:
        return text
    
    cut = text[:limit].rsplit(' ', 1)[0]
    return f'{cut} ({len(text) - len(cut)} more characters)'
