import re


def clean_speaker(label: str) -> str:
    """Normalize a speaker label.
    
    Removes trailing role in parentheses, strips whitespace, and converts
    all-caps names to title case while leaving mixed-case names unchanged.
    """
    # Remove trailing (role) part if present
    label = re.sub(r'\s*\(.*?\)\s*$', '', label).strip()
    
    # Convert all-caps to title case, but only if it looks like a name (no dots or mixed case)
    if label.isupper() and '.' not in label:
        label = label.title()
        
    return label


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
            
            result.append((clean_speaker(speaker.strip()), rest.strip()))
        else:
            # Line without colon and no speaker label - it's a continuation of previous turn
            if result:
                last_speaker, last_text = result[-1]
                result[-1] = (last_speaker, last_text + ' ' + line.strip())
            
    return result


def speaker_names(text: str) -> list[str]:
    """Return distinct speakers in order of first appearance."""
    turns = split_turns(text)
    return list(dict.fromkeys(s for s, _ in turns))
