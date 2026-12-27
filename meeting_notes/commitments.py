import re
from typing import List, Dict

from meeting_notes.speakers import split_turns


def find_commitments(transcript: str) -> List[Dict[str, str]]:
    """Find first-person commitments in a transcript.
    
    Returns a list of dicts with keys 'task', 'owner', and 'quote'.
    Matches sentences starting with 'I'll', 'I will', 'I'm going to', or 'I can take'.
    """
    if not transcript:
        return []

    commitments = []
    for speaker, text in split_turns(transcript):
        text = text.strip().strip('"')
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        for sentence in sentences:
            m = re.match(r"(I'll|I will|I'm going to|I can(?= take))\s+(.*)", sentence, re.IGNORECASE)
            if not m:
                continue
            
            cue = m.group(1)
            task_part = m.group(2)
            
            task = task_part.rstrip('.!')
            if not task:
                continue
            
            task = task[0].upper() + task[1:]
            
            commitments.append({
                "task": task,
                "owner": speaker,
                "quote": sentence.strip()
            })

    return commitments
