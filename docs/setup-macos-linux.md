# Set up on macOS and Linux

## What you need

macOS or Linux, Python 3.12 (python3 --version shows yours), Git, Ollama from https://ollama.com/download, 16 GB of memory and 8 GB of free disk space.

## Set it up

1. Download the project.
```bash
git clone https://github.com/Venil-Chand/meeting-notes-ai.git
```
2. Go into its folder.
```bash
cd meeting-notes-ai
```
3. Create a virtual environment.
```bash
python3 -m venv .venv
```
4. Activate the environment.
```bash
source .venv/bin/activate
```
5. Install the packages the app needs.
```bash
python -m pip install -r requirements.txt -c constraints.txt
```
6. Download Gemma 4, the recommended model (6.6 GB).
```bash
ollama pull gemma4:e4b
```
7. Start the app.
```bash
streamlit run app.py
```

The browser opens the app at http://127.0.0.1:8501. Ctrl+C in this window stops it.

## Start it again later

Open a terminal in the folder meeting-notes-ai, then repeat the steps 4 and 7.
