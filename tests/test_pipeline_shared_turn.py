import json
from meeting_notes.chunking import chunk_turns, format_turns
from meeting_notes.pipeline import generate_notes
from meeting_notes.speakers import split_turns


def test_drop_repeated_action_items():
    talk = "\n".join(f"Omar: Point {i} of the roadmap was about the numbers of the last month and nothing else." for i in range(200))
    first, second = [format_turns(c).splitlines() for c in chunk_turns(split_turns(talk), 6000, overlap=1)][:2]
    assert first[-1] == second[0], "the last turn of the first part is the first turn of the second part"

    def listed(key, line, *versions):
        """What the notes list when the shared turn is this line and each of the two parts words its entry differently."""
        quote, left = line.split(": ", 1)[1], list(versions)
        class Client:
            def chat_json(self, model, system, user, schema=None):
                answer = {"summary": "Talk.", "decisions": [], "action_items": [], "open_questions": []}
                if line in user:
                    answer[key] = [dict(left.pop(0), quote=quote)]
                return json.dumps(answer)
        notes = generate_notes(talk.replace(first[-1], line), Client(), "fake-model")
        return [e.task if key == "action_items" else e.text for e in getattr(notes, key)]

    tasks = [{"task": words, "owner": "Priya", "deadline": "Friday"} for words in ("Send the recap of the demo to the client", "Send a demo recap to the client")]
    got = listed("action_items", "Priya: I'll send the recap of the demo to the client by Friday.", *tasks)
    assert got == ["Send the recap of the demo to the client"], got

    got = listed("decisions", "Alex: We agreed to launch the new website on Tuesday.", {"text": "Launch the new website on Tuesday"}, {"text": "The new website launches on Tuesday"})
    assert got == ["Launch the new website on Tuesday"], got

    got = listed("open_questions", "Sam: Who pays for the translation of the brochure?", {"text": "Who pays for the translation of the brochure?"}, {"text": "Who pays for translating the brochure?"})
    assert got == ["Who pays for the translation of the brochure?"], got
