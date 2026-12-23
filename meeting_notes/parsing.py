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
    
    # Remove 'warnings' and 'not_decided' from data before validation
    data = {k: v for k, v in data.items() if k not in ('warnings', 'not_decided')}

    # Replace every action item dict by a copy without the key 'id'
    if 'action_items' in data and isinstance(data['action_items'], list):
        data['action_items'] = [
            {k: v for k, v in item.items() if k != 'id'}
            for item in data['action_items']
        ]

    try:
        return MeetingNotes.model_validate(data)
    except ValidationError as e:
        raise ValueError(f'The answer is not valid meeting notes: {e}') from e


def answer_schema():
    """Return the JSON schema for an answer with required fields only.

    Returns a schema where summary, decisions, action_items and open_questions are required.
    Decisions and OpenQuestions have text and quote. ActionItems have task, owner, deadline and quote.
    No id, warnings or not_decided are offered.
    """
    schema = MeetingNotes.model_json_schema()

    # Remove 'warnings' and 'not_decided' from top-level properties
    if 'properties' in schema:
        for key in ['warnings', 'not_decided']:
            schema['properties'].pop(key, None)

    # Remove 'id' from ActionItem definition
    if '$defs' in schema and 'ActionItem' in schema['$defs']:
        schema['$defs']['ActionItem']['properties'].pop('id', None)

    # Ensure all properties are required at every level
    for part in [schema, *schema['$defs'].values()]:
        if 'properties' in part:
            part['required'] = list(part['properties'])

    return schema


def notes_json_schema():
    """Return the JSON schema for MeetingNotes."""
    return MeetingNotes.model_json_schema()
