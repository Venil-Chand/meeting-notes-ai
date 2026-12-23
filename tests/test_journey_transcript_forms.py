from meeting_notes.inputs import describe_transcript
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_transcript_with_times_and_names():
    transcript = '[10:02] Alex: Maybe we should redesign the website.\n[10:03] Priya: I\'ll check the pricing page by Friday.'
    notes = generate_notes(transcript, FakeOllamaClient(), 'fake-model')
    
    assert len(notes.action_items) == 1
    action_item = notes.action_items[0]
    assert action_item.owner == 'Priya'
    assert action_item.deadline == 'Friday'
    
    description = describe_transcript(transcript)
    assert '2 speakers' in description


def test_transcript_without_speaker_names():
    transcript = 'We met about the new site. The team agreed to launch on Tuesday.'
    notes = generate_notes(transcript, FakeOllamaClient(), 'fake-model')
    
    description = describe_transcript(transcript)
    assert 'No speaker names were found' in description
    
    assert len(notes.summary) > 0


def test_transcript_with_times_and_names_again():
    transcript = '[10:02] Alex: Maybe we should redesign the website.\n[10:03] Priya: I\'ll check the pricing page by Friday.'
    notes = generate_notes(transcript, FakeOllamaClient(), 'fake-model')
    
    assert len(notes.action_items) == 1
    action_item = notes.action_items[0]
    assert action_item.owner == 'Priya'
    assert action_item.deadline == 'Friday'
    
    description = describe_transcript(transcript)
    assert '2 speakers' in description


def test_transcript_without_speaker_names_again():
    transcript = 'We met about the new site. The team agreed to launch on Tuesday.'
    notes = generate_notes(transcript, FakeOllamaClient(), 'fake-model')
    
    description = describe_transcript(transcript)
    assert 'No speaker names were found' in description
    
    assert len(notes.summary) > 0
