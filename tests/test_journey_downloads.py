import datetime
from meeting_notes.models import MeetingNotes, Decision, ActionItem, OpenQuestion
from meeting_notes.export_md import markdown_download
from meeting_notes.export_csv import action_items_to_csv


def test_markdown_download_pricing():
    notes = MeetingNotes(
        summary='We discussed pricing.',
        decisions=[Decision(text='Keep the price')],
        action_items=[ActionItem(task='Send the slides', owner='Priya', deadline='Friday')],
        open_questions=[OpenQuestion(text='Who tells the team?')]
    )
    text, name = markdown_download(notes, 'Pricing', datetime.date(2027, 2, 5))
    assert [line for line in text.splitlines() if line] == [
        '# Pricing',
        '_Date: 5 February 2027_',
        '## Summary',
        'We discussed pricing.',
        '## Decisions',
        '- Keep the price',
        '## Action items',
        '- **Send the slides** — Owner: Priya; Deadline: Friday',
        '## Open questions',
        '- Who tells the team?',
    ]
    assert name == 'pricing-2027-02-05.md'


def test_action_items_to_csv_pricing():
    notes = MeetingNotes(
        summary='We discussed pricing.',
        decisions=[Decision(text='Keep the price')],
        action_items=[ActionItem(task='Send the slides', owner='Priya', deadline='Friday')],
        open_questions=[OpenQuestion(text='Who tells the team?')]
    )
    assert action_items_to_csv(notes.action_items) == 'Task,Owner,Deadline,Quote\r\nSend the slides,Priya,Friday,\r\n'


def test_markdown_download_empty():
    notes = MeetingNotes()
    text, name = markdown_download(notes, 'Empty', datetime.date(2027, 1, 1))
    assert [line for line in text.splitlines() if line] == [
        '# Empty',
        '_Date: 1 January 2027_',
        '## Summary',
        '_None recorded._',
        '## Decisions',
        '_None recorded._',
        '## Action items',
        '_None recorded._',
        '## Open questions',
        '_None recorded._',
    ]
    assert name == 'empty-2027-01-01.md'


def test_action_items_to_csv_empty():
    notes = MeetingNotes()
    assert action_items_to_csv(notes.action_items) == 'Task,Owner,Deadline,Quote\r\n'
