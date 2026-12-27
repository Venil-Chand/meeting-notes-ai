import csv
import io
import re
import unicodedata
from typing import List

from meeting_notes.models import ActionItem
from meeting_notes.quotes import quote_in_transcript


def safe(v: str) -> str:
    return "'" + v if v[:1] in ('=', '+', '-', '@', '\t', '\r') else v


def action_items_to_csv(items: List[ActionItem], include_quote: bool = True, transcript=None, sort_by_owner: bool = False) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    header = ['Task', 'Owner', 'Deadline']
    if include_quote:
        header.append('Quote')
    if transcript is not None:
        header.append('Quote found')
    if sort_by_owner:
        items = sorted(items, key=lambda a: (a.owner == 'Unassigned', a.owner.lower()))
    w.writerow(header)
    for item in items:
        row = [safe(v.replace('\r\n', '\n').replace('\r', '\n')) for v in [item.task, item.owner, item.deadline]]
        if include_quote:
            row.append(safe(item.quote.replace('\r\n', '\n').replace('\r', '\n')))
        if transcript is not None:
            row.append('yes' if quote_in_transcript(item.quote, transcript) else 'no')
        w.writerow(row)
    return buf.getvalue()


def action_items_to_csv_bytes(items: List[ActionItem], include_quote: bool = True) -> bytes:
    return action_items_to_csv(items, include_quote=include_quote).encode('utf-8-sig')


def csv_filename(title: str, day) -> str:
    ascii_title = unicodedata.normalize('NFKD', title).encode('ascii', 'ignore').decode()
    slug = re.sub(r'[^a-z0-9]+', '-', ascii_title.lower()).strip('-')
    if not slug:
        slug = 'meeting-notes'
    return f'{slug}-action-items-{day.isoformat()}.csv'
