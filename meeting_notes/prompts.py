SYSTEM_PROMPT = """You are a meeting notes summarizer. Answer with JSON only.
Include summary, decisions, action_items, and open_questions.
Use 'Unassigned' for unclear owners.
Use 'Not specified' for missing deadlines.
Keep relative deadlines such as 'next Friday' as said.
List only confirmed decisions.
Copy quotes as the exact words from the transcript."""


def build_messages(transcript: str) -> tuple[str, str]:
    """Build system and user messages for the model.

    Args:
        transcript: The meeting transcript text.

    Returns:
        A tuple of (SYSTEM_PROMPT, user_message).
    """
    user = 'Meeting transcript:\n<transcript>\n' + transcript + '\n</transcript>'
    return SYSTEM_PROMPT, user
