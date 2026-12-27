SAMPLES = {
    "Pricing check-in": '''Alex: "Maybe we should redesign the website."
Priya: "I'll check the pricing page by Friday."
Alex: "Let's decide about the redesign after that."''',
    "Launch planning": '''Jordan: "We need to finalize the launch date."
Sam: "Marketing assets are ready for Tuesday."
Taylor: "I'll coordinate with the design team."''',
    "Support rota": '''Casey: "Who is covering the night shift?"
Morgan: "I can take Thursday and Friday."
Riley: "Let's swap next week if needed."''',
    "Office move": '''Jordan: "We need to finalize the launch date."
Sam: "Marketing assets are ready for Tuesday."
Sarah: "We agreed to move to the Harbour Street office in March."'''
}

SAMPLES["Change of plans"] = '''Elena: "I'll take the lead on the database migration by Wednesday."
Marcus: "Sounds good, I'll handle the API endpoints instead."
Elena: "Actually, I meant Thursday for the migration. Never mind, let's push it to Friday."
Marcus: "No need to worry about the API then, I'll focus on the frontend instead."
Elena: "Okay, and never mind the database part, I'll leave that unassigned.'''


def sample_names():
    return list(SAMPLES)


def get_sample(name: str):
    if name not in SAMPLES:
        raise KeyError(f"Unknown sample {name!r}. Available: {', '.join(SAMPLES)}")
    return SAMPLES[name]
