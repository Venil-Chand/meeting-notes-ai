import re
from meeting_notes.models import Decision
from meeting_notes.models import ActionItem
from meeting_notes.models import OpenQuestion
from html import escape

from meeting_notes.models import MeetingNotes
from meeting_notes.speakers import split_turns


def mark_quotes(text: str, quotes: list[tuple[str, str]]) -> str:
    """Mark quotes in text with HTML <mark> tags."""
    places = []
    for quote, kind in quotes:
        if not quote:
            continue
        m = re.search(re.escape(quote), text, re.IGNORECASE)
        if m:
            places.append((m.start(), m.end(), kind))

    out = ''
    at = 0
    for start, end, kind in sorted(places):
        if start < at:
            continue
        out += escape(text[at:start])
        out += f'<mark class="{kind}">{escape(text[start:end])}</mark>'
        at = end
    return out + escape(text[at:])


def marked_transcript(transcript: str, notes: MeetingNotes) -> str:
    """Return the transcript as HTML with quotes marked."""
    turns = split_turns(transcript)
    if not turns:
        lines = [line for line in transcript.splitlines() if line.strip()]
        turns = [('', line) for line in lines]

    all_quotes = []
    for decision in notes.decisions:
        all_quotes.append((decision.quote, 'decision'))
    for action_item in notes.action_items:
        all_quotes.append((action_item.quote, 'action'))
    for open_question in notes.open_questions:
        all_quotes.append((open_question.quote, 'question'))

    html_parts = []
    for speaker, text in turns:
        if not speaker:
            marked_text = mark_quotes(text, all_quotes)
            html_parts.append(f'<p><span>{marked_text}</span></p>')
        else:
            marked_text = mark_quotes(text, all_quotes)
            html_parts.append(f'<p><b>{escape(speaker)}</b> <span>{marked_text}</span></p>')

    return '<div class="talk">' + ''.join(html_parts) + '</div>'


def example_talk() -> str:
    """Return an example marked transcript for the start page."""
    lines = [
        'Priya: I\'ll update the pricing page by Friday.',
        'Alex: Then we agree, the new plans go live on Monday.',
        'Tomas: Do customers keep their old price when they renew?'
    ]
    transcript = '\n'.join(lines)

    notes = MeetingNotes(
        summary='',
        decisions=[Decision(text='Then we agree, the new plans go live on Monday.', quote="Then we agree, the new plans go live on Monday.")],
        action_items=[ActionItem(task='Update pricing page by Friday', owner='Priya', deadline='Friday', quote="I'll update the pricing page by Friday.")],
        open_questions=[OpenQuestion(text='Do customers keep their old price when they renew?', quote="Do customers keep their old price when they renew?")]
    )

    return marked_transcript(transcript, notes)
