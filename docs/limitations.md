# Known limitations

This page lists the boundaries of what this app can do reliably with a small local model. It helps you understand where simple rules fall short before trusting the generated notes.

## Model size and speed

A small local model overlooks more than a large one because it has less knowledge and reasoning power. A larger one needs more memory and time, and without a graphics card an answer takes several minutes to generate. For example, a complex summary of a technical discussion might take longer than expected on a basic machine. Tip: read the notes before you share them.

## Languages

The rules for decisions, promises and deadlines know only English words, and the app was tested with English meetings only. If you paste a transcript in Spanish or French, the model may misunderstand the meaning of key terms. For example, a promise to deliver by "next week" might be misread if the language is not English. Tip: check notes in another language line by line.

## Relative dates

The phrase 'next Friday' stays as somebody said it, because the app does not work out the calendar date from that relative expression. If today is Monday, next Friday could mean any Friday in the future depending on how the speaker meant it. For example, a deadline written as "next Friday" will remain vague until you edit it manually. Tip: write the date into the Deadline field yourself.

## Long meetings

A transcript of more than 12,000 characters is read in parts, so the model never sees the whole meeting at once. It writes the summary from the summaries of the parts, which can lose context between sections. For example, a decision made early might be forgotten when summarizing a later topic. Tip: split a very long meeting by its topics.

## Speaker labels

Every line should start with a name and a colon, such as 'Priya: ...'. Without names more tasks stay Unassigned because the model cannot tell who said what. For example, if two people speak without labels, their promises get mixed together in the notes. Tip: add the names before you generate the notes.

## Evidence checks

The app compares every quote with the transcript to prove that the words were said. This proves that the words were said, not that the note draws the right conclusion from them. For example, a quote might match exactly but still be misinterpreted in context. Tip: read the quote below each note.
