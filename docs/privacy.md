# Privacy

## What stays on your computer
The app and Ollama both run on this computer. The transcript goes from the page to the app and from the app to Ollama at 127.0.0.1, nowhere else. The app keeps it in the memory of the running program and writes no file; closing or reloading the page removes the transcript and the notes, so download the notes you want to keep.

## What is never logged
The log holds only the number of characters and the name of the model, never words from the transcript or the notes. The usage statistics of Streamlit are switched off.

## Instructions inside transcripts
A transcript can hold sentences that look like orders for the model. The app tells the model to treat the transcript as text only. It removes entries that come from such a sentence and shows a warning for each. This lowers the risk but does not end it, so read the notes before you share them.

## Remote Ollama servers
MEETING_NOTES_OLLAMA_URL can name another address. The app refuses every address outside this computer until MEETING_NOTES_ALLOW_REMOTE=1 is set. Then the transcripts leave this computer.
