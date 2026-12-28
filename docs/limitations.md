# Known limitations

This page explains where a small local model and simple rules fall short before you trust the notes. It helps you understand what to expect when using this app for your meetings.

## Model size and speed

A small local model overlooks more than a large one; a larger one needs more memory and time, and without a graphics card an answer takes several minutes. For example, if you paste a long transcript into the input box, the system might pause while it processes the text on your computer. Tip: read the notes before you share them.

## Languages

The rules for decisions, promises and deadlines know only English words, and the app was tested with English meetings only. If you paste a transcript in Spanish or French, the model may misunderstand the context or miss important details. Tip: check notes in another language line by line.

## Relative dates

'next Friday' stays as somebody said it, because the app does not work out the calendar date. For instance, if someone says they will finish a task next Friday, the summary will keep that phrase without converting it to a specific day. Tip: write the date into the Deadline field yourself.

## Long meetings

A transcript of more than 12,000 characters is read in parts, so the model never sees the whole meeting at once; it writes the summary from the summaries of the parts. Imagine a two-hour discussion that gets split into smaller chunks for processing. Tip: split a very long meeting by its topics.

## Speaker labels

Every line should start with a name and a colon, such as 'Priya: ...'. Without names more tasks stay Unassigned because the system cannot tell who said what. For example, if you paste text without speaker tags, all action items will be marked as unassigned. Tip: add the names before you generate the notes.

## Evidence checks

The app compares every quote with the transcript. This proves that the words were said, not that the note draws the right conclusion from them. For instance, a summary might quote a sentence accurately but still misinterpret its meaning. Tip: read the quote below each note.
