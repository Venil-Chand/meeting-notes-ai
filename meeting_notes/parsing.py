import json

from meeting_notes.models import MeetingNotes


def extract_json_object(text: str) -> dict:
    """Extract the first JSON object from text.
    
    Args:
        text: The input string to search for a JSON object.
        
    Returns:
        A dictionary representing the first found JSON object.
        
    Raises:
        ValueError: If no valid JSON object is found or if the result is not a dict.
    """
    start = text.find('{')
    if start == -1:
        raise ValueError("No JSON object found in text")
    
    end = text.rfind('}')
    if end < start:
        raise ValueError("Invalid JSON structure: closing brace before opening brace")
    
    json_str = text[start:end + 1]
    
    try:
        result = json.loads(json_str)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON: {e}")
    
    if not isinstance(result, dict):
        raise ValueError("Extracted JSON object is not a dictionary")
        
    return result


def notes_json_schema() -> dict:
    """Return the JSON schema for MeetingNotes."""
    return MeetingNotes.model_json_schema()


def parse_notes(raw) -> MeetingNotes:
    """Parse raw text or dict into a validated MeetingNotes model.
    
    Args:
        raw: Either a string containing JSON (possibly in markdown code blocks) 
             or a dictionary representing the notes.
        
    Returns:
        A MeetingNotes instance with validated data.
        
    Raises:
        ValueError: If the input cannot be parsed into valid meeting notes.
    """
    if isinstance(raw, dict):
        data = raw
    else:
        try:
            data = extract_json_object(raw)
        except ValueError as e:
            raise ValueError(f"The answer is not valid meeting notes: {e}")
    
    # Coerce plain strings and nulls before validation
    for key in ('decisions', 'open_questions', 'action_items'):
        items = data.get(key) or []
        if isinstance(items, list):
            if key in ('decisions', 'open_questions'):
                items = [{'text': s} if isinstance(s, str) else s for s in items]
            elif key == 'action_items' and not items:
                # null list stays as empty list
                pass
        data[key] = items
    
    try:
        return MeetingNotes.model_validate(data)
    except Exception as e:
        raise ValueError(f"The answer is not valid meeting notes: {e}")
