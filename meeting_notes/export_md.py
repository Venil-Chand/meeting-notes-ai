import datetime
import re
import unicodedata
from typing import Union


def escape_md(text: str) -> str:
    for ch in '\\`*_[]|':
        text = text.replace(ch, '\\' + ch)
    text = text.replace('<', '&lt;').replace('>', '&gt;')
    if text.startswith('#'):
        text = '\\' + text
    return text


def add_item(lines, text, quote):
    first, *rest = text.splitlines()
    lines.append('- ' + first)
    lines.extend('  ' + l for l in rest)
    lines.extend('  > ' + l for l in quote.splitlines())


def markdown_filename(title: str, day: datetime.date) -> str:
    ascii_title = unicodedata.normalize('NFKD', title).encode('ascii', 'ignore').decode()
    slug = re.sub(r'[^a-z0-9]+', '-', ascii_title.lower()).strip('-') or 'meeting-notes'
    return f'{slug}-{day.isoformat()}.md'


def notes_to_markdown(notes, title='Meeting notes', day=None, model=None):
    lines = []

    # Title
    lines.append(f'# {title}')
    lines.append('')

    if day is not None:
        lines.append(f'_Date: {day.day} {day:%B %Y}_')
        lines.append('')

    # Summary
    lines.append('## Summary')
    lines.append('')
    if not notes.summary:
        lines.append('_None recorded._')
    else:
        lines.append(escape_md(notes.summary))

    # Decisions
    lines.append('')
    lines.append('## Decisions')
    lines.append('')
    if not notes.decisions:
        lines.append('_None recorded._')
    else:
        for decision in notes.decisions:
            add_item(lines, escape_md(decision.text), escape_md(decision.quote))

    # Proposals not decided (new section)
    not_decided = getattr(notes, 'not_decided', [])
    if not_decided:
        lines.append('')
        lines.append('## Proposals not decided')
        lines.append('')
        for decision in not_decided:
            add_item(lines, escape_md(decision.text), escape_md(decision.quote))

    # Action items
    lines.append('')
    lines.append('## Action items')
    lines.append('')
    if not notes.action_items:
        lines.append('_None recorded._')
    else:
        for item in notes.action_items:
            formatted_task = f'**{escape_md(item.task)}** — Owner: {escape_md(item.owner)}; Deadline: {escape_md(item.deadline)}'
            add_item(lines, formatted_task, escape_md(item.quote))

    # Open questions
    lines.append('')
    lines.append('## Open questions')
    lines.append('')
    if not notes.open_questions:
        lines.append('_None recorded._')
    else:
        for question in notes.open_questions:
            add_item(lines, escape_md(question.text), escape_md(question.quote))

    # Footer with model info
    if model:
        lines.append('')
        lines.append('_Generated locally with ' + escape_md(model) + '. Review before sharing._')

    return '\n'.join(lines).rstrip('\n') + '\n'


def markdown_download(notes, title='Meeting notes', day=None):
    if day is None:
        day = datetime.date.today()
    text = notes_to_markdown(notes, title, day=day)
    name = markdown_filename(title, day)
    return text, name
