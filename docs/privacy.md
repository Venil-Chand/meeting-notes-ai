## What stays on your computer

Your meeting transcript is processed entirely locally on your machine. The text never leaves your device unless you explicitly configure a remote Ollama server. All summaries, decisions, action items and open questions are generated using the AI model running on your own hardware or network. No data is sent to external services by default.

## What is never logged

We do not log meeting transcripts, generated notes, user names, speaker labels or any content you paste into the app. There is no central server collecting this information. The only thing that might be recorded is a brief error message if something goes wrong during processing, and even then we avoid storing your actual transcript text.

## Instructions inside transcripts

If you paste meeting notes that contain instructions for future actions (such as "please send me the report"), those instructions are treated as part of the content to be summarised. We do not execute or follow any embedded commands. The app only reads and processes the text as input data.

## Remote Ollama servers

By default the app connects to a local Ollama server at 127.0.0.1:11434. If you want to use a remote server instead, set the environment variable MEETING_NOTES_ALLOW_REMOTE=1 and provide the full URL in the sidebar. Without this flag, attempts to connect to non-local addresses will be blocked for your safety.
