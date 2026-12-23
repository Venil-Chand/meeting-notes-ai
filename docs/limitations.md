# Known limitations

This application relies on a small local model and simple rule-based heuristics to process meeting transcripts. While this setup ensures privacy and low latency, it introduces specific constraints that users should be aware of before trusting the generated notes. Understanding these boundaries helps prevent misinterpretation of critical information.

## Model size and speed
The locally installed model prioritizes efficiency over comprehensive knowledge. It may occasionally miss nuanced context or hallucinate details when processing highly technical jargon or obscure domain-specific terminology. For best results, keep transcripts focused on standard business topics rather than niche scientific debates. If you notice frequent inaccuracies in specialized fields, consider switching to a larger cloud-based model for those specific sessions.

## Languages
The system is optimized for English text and performs significantly better with that language. While it can attempt to process other languages, the quality of summaries and decisions may degrade substantially outside of English. For international meetings, ensure all participants speak clear English or provide transcripts in English beforehand. The model does not support real-time translation features, so multilingual sessions require careful pre-processing.

## Relative dates
The application struggles with relative date references like "next Friday" without a clear anchor point in the transcript. If the meeting occurs on a specific day but the transcript lacks explicit date mentions, the model may misinterpret "next Friday" as referring to an incorrect week. Always include the current date at the start of your transcript or add it manually before processing. This simple step dramatically improves deadline accuracy and prevents scheduling conflicts.

## Long meetings
Processing very long transcripts can lead to incomplete summaries or missed action items due to context window limitations. If a meeting exceeds typical durations, consider splitting the transcript into logical segments based on agenda items or speakers. The system may lose track of earlier decisions when processing continuous text beyond its optimal length. Breaking down lengthy sessions ensures more reliable extraction of commitments and questions.

## Speaker labels
The model depends on consistent speaker identification throughout the transcript. If speaker names change frequently or are not clearly labeled, the system may attribute statements to the wrong person. Ensure your recording software exports transcripts with stable speaker identifiers. Inconsistent labeling can lead to confused ownership assignments and incorrect attribution of decisions made during the discussion.

## Evidence checks
The application does not verify claims against external sources or databases. It relies solely on the provided transcript text, meaning any factual errors in the original recording will be preserved in the output. Always cross-reference generated summaries with your meeting minutes or recordings before distributing them to stakeholders. The system cannot independently validate statistics, quotes, or technical specifications mentioned during the conversation.
