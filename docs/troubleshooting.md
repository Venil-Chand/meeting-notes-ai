# Troubleshooting

## Ollama is not running

**You see:** The app cannot reach Ollama.

**What to do:** Start the Ollama app, or run ollama serve in a second terminal. Then generate the notes again.

```bash
ollama serve
```

## The model is not installed

**You see:** Model gemma4:e4b is not installed.

**What to do:** Run ollama pull gemma4:e4b in a terminal and reload the page.

```bash
ollama pull gemma4:e4b
```

## Generation is slow or times out

**You see:** The model did not answer in time.

**What to do:** Raise 'Timeout (seconds)' in the sidebar or choose a smaller model under 'Ollama model'. Without a graphics card several minutes are normal.

## The file is not UTF-8

**You see:** This file is not UTF-8 text.

**What to do:** Open the file in Notepad, choose Save as and the encoding UTF-8, and upload it again.

## PowerShell will not run the activate script

**You see:** PowerShell says that running scripts is disabled on this system.

**What to do:** Run Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass in the same window, then the activate script again. The setting ends when the window is closed.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```
