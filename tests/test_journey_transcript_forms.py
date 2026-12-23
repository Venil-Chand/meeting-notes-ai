import subprocess
import sys

from meeting_notes.inputs import describe_transcript
from meeting_notes.pipeline import generate_notes
from meeting_notes.fake_client import FakeOllamaClient


def test_transcript_with_times_and_names():
    """Test transcript with times and names, ending with Priya's promise."""
    transcript = '[10:02] Alex: Maybe we should redesign the website.\n[10:03] Priya: I\'ll check the pricing page by Friday.'
    
    description = describe_transcript(transcript)
    assert '2 speakers' in description
    
    notes = generate_notes(transcript, FakeOllamaClient(), 'fake-model')
    
    action_item_keys = [(a.owner, a.deadline) for a in notes.action_items]
    assert action_item_keys == [('Priya', 'Friday')]


def test_transcript_without_speaker_names():
    """Test transcript with no speaker names."""
    transcript = 'We met about the new site. The team agreed to launch on Tuesday.'
    
    description = describe_transcript(transcript)
    assert 'No speaker names were found' in description
    
    notes = generate_notes(transcript, FakeOllamaClient(), 'fake-model')
    
    assert notes.summary != ''


def test_transcript_with_times_and_names_again():
    """Test transcript with times and names again."""
    transcript = '[10:02] Alex: Maybe we should redesign the website.\n[10:03] Priya: I\'ll check the pricing page by Friday.'
    
    notes = generate_notes(transcript, FakeOllamaClient(), 'fake-model')
    
    action_item_keys = [(a.owner, a.deadline) for a in notes.action_items]
    assert action_item_keys == [('Priya', 'Friday')]
