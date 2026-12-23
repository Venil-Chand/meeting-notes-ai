import csv
import io
import unicodedata
from datetime import date
from typing import List
from meeting_notes.models import ActionItem
from meeting_notes.quotes import quote_in_transcript


def slugify(title: str) -> str:
    """Convert title to a safe filename slug."""
    normalized = unicodedata.normalize('NFKD', title)
    ascii_str = normalized.encode('ascii', 'ignore').decode('ascii')
    lower = ascii_str.lower()
    slug = ''.join(c if c.isalnum() else '-' for c in lower)
    slug = slug.strip('-')
    return slug or 'meeting-notes'


def csv_filename(title: str, day: date) -> str:
    """Generate a CSV filename from title and date."""
    slug = slugify(title)
    iso_date = day.isoformat()
    return f'{slug}-action-items-{iso_date}.csv'


def safe(v: str) -> str:
    """Prefix cells starting with formula characters to prevent CSV injection."""
    if v[:1] in ('=', '+', '-', '@', '\t', '\r'):
        return "'" + v
    return v


def action_items_to_csv(items: List[ActionItem], sort_by_owner: bool = False, include_quote: bool = True, transcript: str | None = None) -> str:
    """Export action items as CSV, optionally sorted by owner (case-insensitive, Unassigned last)."""
    if sort_by_owner:
        sorted_items = sorted(items, key=lambda a: (a.owner == 'Unassigned', a.owner.lower()))
    else:
        sorted_items = items
    
    buf = io.StringIO()
    w = csv.writer(buf)
    headers = ['Task', 'Owner', 'Deadline']
    if include_quote:
        headers.append('Quote')
    if transcript is not None:
        headers.append('Quote found')
    w.writerow(headers)
    for item in sorted_items:
        cleaned_item = {
            'task': item.task.replace('\r\n', '\n').replace('\r', '\n'),
            'owner': item.owner.replace('\r\n', '\n').replace('\r', '\n'),
            'deadline': item.deadline.replace('\r\n', '\n').replace('\r', '\n'),
            'quote': item.quote.replace('\r\n', '\n').replace('\r', '\n'),
        }
        row = [safe(v) for v in [cleaned_item['task'], cleaned_item['owner'], cleaned_item['deadline']]]
        if include_quote:
            row.append(safe(cleaned_item['quote']))
        if transcript is not None:
            found = 'yes' if quote_in_transcript(cleaned_item['quote'], transcript) else 'no'
            row.append(found)
        w.writerow(row)
    return buf.getvalue()


def action_items_to_csv_bytes(items: List[ActionItem], sort_by_owner: bool = False, include_quote: bool = True, transcript: str | None = None) -> bytes:
    csv_text = action_items_to_csv(items, sort_by_owner=sort_by_owner, include_quote=include_quote, transcript=transcript)
    return csv_text.encode('utf-8-sig')
