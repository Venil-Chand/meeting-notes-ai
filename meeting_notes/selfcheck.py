import os
import sys

import streamlit as st
import pydantic

from meeting_notes.ollama_client import DEFAULT_URL, OllamaClient


def main():
    print(f"Python {sys.version_info.major}.{sys.version_info.minor}")
    print(f"streamlit: {st.__version__}")
    print(f"pydantic: {pydantic.__version__}")

    url = os.environ.get("MEETING_NOTES_OLLAMA_URL") or DEFAULT_URL
    try:
        models = OllamaClient(base_url=url, timeout=5).list_models()
        print(f'Ollama: reachable, models installed: {len(models)}')
    except Exception:
        print(f'Ollama: not reachable at {url}')


if __name__ == '__main__':
    main()
