# Troubleshooting Guide

## Ollama is not running

**Symptom:** You see an error like `Connection refused` or `Ollama is not running`.

**Fix:** Start the Ollama server by running:
```bash
ollama serve
```

## The model is not installed

**Symptom:** You get a message saying `Model not found` or similar.

**Fix:** Pull the required model using:
```bash
ollama pull <model_name>
```

## Generation is slow or times out

**Symptom:** The app hangs for a long time or shows a timeout error.

**Fix:** 
1. In the sidebar, raise the `Timeout (seconds)` setting to allow more time for generation.
2. Alternatively, choose a smaller model under the `Ollama model` dropdown in the sidebar.

## The file is not UTF-8

**Symptom:** You see encoding errors like `UnicodeDecodeError` or garbled text.

**Fix:** Open the file in Notepad, choose "Save As", and set the encoding to UTF-8 before saving again.

## PowerShell will not run the activate script

**Symptom:** Running the activation script fails with an execution policy error.

**Fix:** Run the following command in PowerShell to allow running scripts:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then try running the activate script again.
