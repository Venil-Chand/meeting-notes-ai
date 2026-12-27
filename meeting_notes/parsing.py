import json
import re

from pydantic import ValidationError

from meeting_notes.models import MeetingNotes


def repair_json(text: str) -> str:
    """Remove trailing commas before } or ] and convert curly quotes to straight ones."""
    text = text.replace('\u201c', '"').replace('\u201d', '"')
    text = re.sub(r',\s*([}\]])', r'\1', text)
    return text


def extract_json_object(text: str) -> dict:
    """Extract the first JSON object from text, ignoring surrounding noise."""
    start = text.find('{')
    if start == -1:
        raise ValueError("No JSON object found in text.")
    end = text.rfind('}')
    if end < start:
        raise ValueError("Invalid JSON structure found in text.")
    candidate = text[start : end + 1]
    try:
        obj = json.loads(candidate)
    except json.JSONDecodeError as e:
        repaired = repair_json(candidate)
        try:
            obj = json.loads(repaired)
        except json.JSONDecodeError:
            raise ValueError(f"Failed to parse JSON: {e}") from e
    if not isinstance(obj, dict):
        raise ValueError("Extracted JSON object is not a dictionary.")
    return obj


def parse_notes(raw) -> MeetingNotes:
    """Parse raw text or dict into a validated MeetingNotes instance."""
    if isinstance(raw, dict):
        data = raw
    else:
        try:
            data = extract_json_object(raw)
        except ValueError as e:
            raise ValueError(f"The answer is not valid meeting notes: {e}") from e

    for key in ('decisions', 'open_questions', 'action_items'):
        value = data.get(key) or []
        if isinstance(value, (str, dict)):
            value = [value]
        if key != 'action_items' and isinstance(value, list):
            value = [{'text': v} if isinstance(v, str) else v for v in value]
        data[key] = value

    # Remove 'warnings' and 'not_decided' from the input data to prevent them from being validated
    data = {k: v for k, v in data.items() if k not in ('warnings', 'not_decided')}
    
    # Remove 'id' from action_items entries so they get new IDs on validation
    if isinstance(data['action_items'], list):
        data['action_items'] = [
            {k: v for k, v in item.items() if k != 'id'} 
            if isinstance(item, dict) else item 
            for item in data['action_items']
        ]

    try:
        return MeetingNotes.model_validate(data)
    except ValidationError as e:
        raise ValueError(f"The answer is not valid meeting notes: {e}") from e


def answer_schema() -> dict:
    """Return a JSON schema for the model to fill every field, with no optional fields."""
    schema = MeetingNotes.model_json_schema()
    
    # Remove 'warnings' and 'not_decided' from top-level properties if they exist
    schema['properties'].pop('warnings', None)
    schema['properties'].pop('not_decided', None)
    
    # Process all definitions (nested models like Decision, ActionItem, OpenQuestion)
    for part in schema.get('$defs', {}).values():
        part['properties'].pop('id', None)
    
    # Set required fields to be exactly the properties available
    schema['required'] = list(schema['properties'])
    for part in schema.get('$defs', {}).values():
        part['required'] = list(part['properties'])
        
    return schema
