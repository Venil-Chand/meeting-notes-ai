import datetime
import re
import unicodedata
from typing import Any


def escape_md(text: str) -> str:
    for ch in '\\`*_[]|':
        text = text.replace(ch, '\\' + ch)
    text = text.replace('<', '&lt;').replace('>', '&gt;')
    if text.startswith('#'):
        text = '\\' + text
    return text


def add_item(lines: list[str], bullet: str, quote: str) -> None:
    first, *rest = bullet.splitlines()
    lines.append(first)
    lines.extend('  ' + l for l in rest)
    if quote:
        lines.extend('  > ' + l for l in quote.splitlines())


def markdown_filename(title: str, day: datetime.date) -> str:
    ascii_text = unicodedata.normalize('NFKD', title).encode('ascii', 'ignore').decode()
    slug = re.sub(r'[^a-z0-9]+', '-', ascii_text.lower()).strip('-') or 'meeting-notes'
    return f'{slug}-{day.isoformat()}.md'


def notes_to_markdown(notes: Any, title: str = 'Meeting notes', day: datetime.date = None, model: str = None) -> str:
    lines: list[str] = []
    lines.append(f'# {escape_md(title)}')
    lines.append('')

    if day is not None:
        lines.append(f'_Date: {day.day} {day:%B %Y}_')
        lines.append('')

    # Summary section
    lines.append('## Summary')
    lines.append('')
    if notes.summary:
        lines.append(escape_md(notes.summary))
    else:
        lines.append('_None recorded._')
    lines.append('')

    # Decisions section
    lines.append('## Decisions')
    lines.append('')
    for decision in notes.decisions:
        bullet = f'- {escape_md(decision.text)}'
        quote = escape_md(decision.quote)
        add_item(lines, bullet, quote)
    if not notes.decisions:
        lines.append('_None recorded._')
    lines.append('')

    # Proposals not agreed section (only if not_decided exists and is non-empty)
    not_decided = getattr(notes, 'not_decided', [])
    if not_decided:
        lines.append('## Proposals not agreed')
        lines.append('')
        for decision in not_decided:
            bullet = f'- {escape_md(decision.text)}'
            quote = escape_md(decision.quote)
            add_item(lines, bullet, quote)
        lines.append('')

    # Action items section
    lines.append('## Action items')
    lines.append('')
    for item in notes.action_items:
        formatted_task = f'- **{escape_md(item.task)}** — Owner: {escape_md(item.owner)}; Deadline: {escape_md(item.deadline)}'
        quote = escape_md(item.quote)
        add_item(lines, formatted_task, quote)
    if not notes.action_items:
        lines.append('_None recorded._')
    lines.append('')

    # Open questions section
    lines.append('## Open questions')
    lines.append('')
    for question in notes.open_questions:
        bullet = f'- {escape_md(question.text)}'
        quote = escape_md(question.quote)
        add_item(lines, bullet, quote)
    if not notes.open_questions:
        lines.append('_None recorded._')
    lines.append('')

    # Footer with model info if provided
    if model:
        lines.append('')
        lines.append(f'_Generated locally with {model}. Review before sharing._')

    return '\n'.join(lines).rstrip('\n') + '\n'


def markdown_download(notes: Any, title: str = 'Meeting notes', day: datetime.date = None) -> tuple[str, str]:
    if day is None:
        day = datetime.date.today()
    text = notes_to_markdown(notes, title, day)
    name = markdown_filename(title, day)
    return text, name
