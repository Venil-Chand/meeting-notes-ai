import json
import re

from pydantic import ValidationError

from meeting_notes.models import MeetingNotes


def repair_json(text: str) -> str:
    """Repair common JSON mistakes.

    Removes trailing commas before } or ] and converts curly double quotes to straight ones.
    """
    text = text.replace('\u201c', '"').replace('\u201d', '"')
    text = re.sub(r',\s*([}\]])', r'\1', text)
    return text


def extract_json_object(text: str) -> dict:
    """Extract the first JSON object from text.

    Returns the parsed dict of the first JSON object found.
    Raises ValueError if no valid JSON object is found or if it's not a dict.
    """
    start = text.find('{')
    end = text.rfind('}')
    
    if start == -1 or end < start:
        raise ValueError("No JSON object found in text")
    
    candidate = text[start:end + 1]
    
    try:
        result = json.loads(candidate)
    except json.JSONDecodeError:
        repaired = repair_json(candidate)
        try:
            result = json.loads(repaired)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format") from None
    
    if not isinstance(result, dict):
        raise ValueError("Extracted JSON is not a dict")
    
    return result


def parse_notes(raw) -> MeetingNotes:
    """Parse raw text or dict into a validated MeetingNotes object.

    Accepts a JSON string (fenced or with prose) or a dict and returns MeetingNotes.
    Invalid data raises ValueError whose message contains 'meeting notes'.
    """
    if isinstance(raw, dict):
        data = raw
    else:
        try:
            data = extract_json_object(raw)
        except ValueError as e:
            raise ValueError(f'The answer is not valid meeting notes: {e}') from e
    
    # Coerce common shapes before validation
    for key in ('decisions', 'open_questions', 'action_items'):
        if key in data:
            value = data[key]
            if value is None:
                data[key] = []
            elif isinstance(value, list):
                # For decisions and open_questions, convert plain strings to dicts
                if key in ('decisions', 'open_questions'):
                    data[key] = [
                        {'text': s} if isinstance(s, str) else s 
                        for s in value
                    ]
    
    try:
        return MeetingNotes.model_validate(data)
    except ValidationError as e:
        raise ValueError(f'The answer is not valid meeting notes: {e}') from e


def notes_json_schema():
    """Return the JSON schema for MeetingNotes."""
    return MeetingNotes.model_json_schema()
