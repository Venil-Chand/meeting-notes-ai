SYSTEM_PROMPT = """Answer with JSON only. Include summary, decisions, action_items, open_questions. Use 'Unassigned' for unclear owners and 'Not specified' for missing deadlines. Keep relative deadlines such as 'next Friday' as said. List only confirmed decisions. Copy quotes as the exact words from the transcript.

Summary rules:
Write at most 5 sentences.
Do not add facts.
Keep uncertain points uncertain.
Say what was left undecided.

Decision rules:
Only explicitly confirmed choices count as decisions. Suggestions, rejected proposals, and deferred decisions are not decisions."""


def build_messages(transcript: str) -> tuple[str, str]:
    """Wrap the transcript for the model."""
    user = 'Meeting transcript:\n<transcript>\n' + transcript + '\n</transcript>'
    return (SYSTEM_PROMPT, user)
