# Install on Windows

## What you need

Windows 10 or 11, Python 3.12 from https://www.python.org/downloads/, Git from https://git-scm.com/downloads, Ollama from https://ollama.com/download, 16 GB of memory and 8 GB of free disk space.

## Set it up

1. Download the project.
```powershell
git clone https://github.com/Venil-Chand/meeting-notes-ai.git
```
2. Go into its folder.
```powershell
cd meeting-notes-ai
```
3. Create a virtual environment.
```powershell
py -3.12 -m venv .venv
```
4. Allow scripts, only for this PowerShell window.
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```
5. Activate the environment.
```powershell
.venv\Scripts\Activate.ps1
```
6. Install the packages the app needs.
```powershell
python -m pip install -r requirements.txt -c constraints.txt
```
7. Download Gemma 4, the recommended model (6.6 GB).
```powershell
ollama pull gemma4:e4b
```
8. Start the app.
```powershell
streamlit run app.py
```

The browser opens the app at http://127.0.0.1:8501. Ctrl+C in this window stops it.

## Start it again later

Open PowerShell in the folder meeting-notes-ai, then repeat the steps 4, 5 and 8.
