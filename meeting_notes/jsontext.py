import json
import re


def extract_json_object(text: str) -> dict:
    """Extract the first JSON object from a string that may contain chatter.
    
    Args:
        text: Input string potentially containing JSON wrapped in code fences or text.
        
    Returns:
        A dictionary parsed from the first valid JSON object found.
        
    Raises:
        ValueError: If no valid JSON object can be extracted.
    """
    # Try to find a JSON block within markdown code fences
    fence_pattern = r'```(?:json)?\s*(.*?)\s*```'
    match = re.search(fence_pattern, text, re.DOTALL)
    
    if match:
        json_str = match.group(1).strip()
        try:
            result = json.loads(json_str)
            if isinstance(result, dict):
                return result
        except json.JSONDecodeError as e:
            raise ValueError(f"No valid JSON object could be extracted from the provided text. {e}") from e
    
    # Try to find a raw JSON object if no code fences are present
    try:
        result = json.loads(text)
        if isinstance(result, dict):
            return result
    except json.JSONDecodeError as e:
        raise ValueError(f"No valid JSON object could be extracted from the provided text. {e}") from e
    
    raise ValueError("No valid JSON object could be extracted from the provided text.")
