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
    text = text.replace('\r\n', '\n').replace('\r', '\n').strip()
    if not text:
        raise ValueError('Paste or upload a transcript first.')
    if len(text) > MAX_CHARS:
        raise ValueError(f'Transcripts are limited to {MAX_CHARS:,} characters.')
    if '\x00' in text:
        raise ValueError('This looks like a binary file, not a text transcript.')
    return text


def split_turns(text: str) -> list[tuple[str, str]]:
    """Split a transcript into (speaker, text) tuples."""
    if not text.strip():
        return []
    
    result = []
    for line in text.splitlines():
        if not line.strip():
            continue
        
        speaker, sep, rest = line.partition(':')
        
        if sep and speaker.strip():
            # Check if this line is a continuation (no colon)
            if ':' not in line:
                if result:
                    last_speaker, last_text = result[-1]
                    result[-1] = (last_speaker, last_text + ' ' + line.strip())
                continue
            
            result.append((speaker.strip(), rest.strip()))
        else:
            # Line without colon and no speaker label - it's a continuation of previous turn
            if result:
                last_speaker, last_text = result[-1]
                result[-1] = (last_speaker, last_text + ' ' + line.strip())
            
    return result


def transcript_stats(text: str) -> dict[str, int]:
    """Return word count, non-empty lines and distinct speakers."""
    turns = split_turns(text)
    words = sum(len(t.split()) for _, t in turns)
    lines = len([t for t in text.splitlines() if t.strip()])
    speakers = len({s for s, _ in turns})
    return {"words": words, "lines": lines, "speakers": speakers}


def describe_transcript(text: str) -> str:
    """Return a summary string of the transcript stats."""
    stats = transcript_stats(text)
    return f"Transcript ready: {stats['words']} words, {stats['lines']} lines, {stats['speakers']} speakers."


def preview(text: str, limit: int = 300) -> str:
    """Return a short preview of the text if it exceeds the limit."""
    if len(text) <= limit:
        return text
    
    cut = text[:limit].rsplit(' ', 1)[0]
    return f'{cut} ({len(text) - len(cut)} more characters)'
