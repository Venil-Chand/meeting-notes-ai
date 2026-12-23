# macOS and Linux Setup Guide

Follow these steps to install dependencies and run the Meeting Notes AI app on macOS or Linux.

## Prerequisites

- Python 3.10 or higher installed (e.g., via [python.org](https://www.python.org/downloads/) or your system package manager)
- `ollama` installed ([download here](https://ollama.com/download))

## Installation Steps

1. **Create a virtual environment**  
   ```bash
   python3 -m venv .venv
   ```

2. **Activate the virtual environment**  
   ```bash
   source .venv/bin/activate
   ```

3. **Install dependencies**  
   ```bash
   python -m pip install -r requirements.txt -c constraints.txt
   ```

4. **Pull a model**  
   ```bash
   ollama pull gemma4:e4b
   ```

5. **Run the app**  
   ```bash
   streamlit run app.py
   ```

Your browser should open automatically at `http://localhost:8501`. If not, visit that URL manually.
