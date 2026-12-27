# Release notes
## 1.0.0
This is the first release of Meeting Notes AI.
- Users can paste a transcript, upload a file, or select an invented sample to begin.
- A local Ollama model generates structured meeting notes from the provided text.
- The default model for generation is Gemma 4, which works well on most systems.
- Each note includes a summary, confirmed decisions, action items with owners and deadlines, and open questions.
- Every entry displays its original quote from the transcript to support verification.
- All notes can be edited directly in the interface before saving or exporting.
- Results are saved as Markdown files, while action items are also exported as CSV.
- Privacy is ensured because transcripts stay on the user's computer and never leave it.
- An evaluation feature scores a model using invented meetings to help tune performance.
- Known limitations of the application are described in [limitations.md](limitations.md).
