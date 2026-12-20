import codecs
from typing import Union


def decode_transcript(data: bytes) -> str:
    """Decode transcript bytes to string.
    
    Handles UTF-8 with or without BOM, normalizes line endings to \n.
    Raises ValueError for empty input or invalid UTF-8 sequences.
    """
    if not data:
        raise ValueError("Transcript cannot be empty")
    
    try:
        text = codecs.decode(data, 'utf-8', errors='strict')
    except UnicodeDecodeError as e:
        raise ValueError(f"Invalid UTF-8 sequence in transcript: {e}") from None
    
    # Remove BOM if present (it is a valid UTF-8 sequence but should be stripped)
    if text.startswith('\ufeff'):
        text = text[1:]
    
    if not text.strip():
        raise ValueError("Transcript cannot be empty after decoding")
    
    return text.replace('\r\n', '\n').replace('\r', '\n')
