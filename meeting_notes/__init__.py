__version__ = '1.0.0'

from .pipeline import generate_notes
from .models import MeetingNotes
from .ollama_client import OllamaClient
from .export_md import notes_to_markdown
from .export_csv import action_items_to_csv

__all__ = [
    "generate_notes",
    "MeetingNotes",
    "OllamaClient",
    "notes_to_markdown",
    "action_items_to_csv",
]
