SAMPLES = {
    "Pricing check-in": '''Alex: "Maybe we should redesign the website."
Priya: "I'll check the pricing page by Friday."
Alex: "Let's decide about the redesign after that."''',
    "Launch planning": '''Jordan: "We need to finalize the marketing assets."
Taylor: "The logo is ready, but the copy needs review."
Jordan: "I'll send over the draft by tomorrow morning."''',
    "Support rota": '''Casey: "Who can cover the night shift next week?"
Morgan: "I'm available Tuesday and Wednesday."
Casey: "Great, thanks for stepping up."'''
}

def sample_names():
    return list(SAMPLES)

def get_sample(name):
    if name not in SAMPLES:
        raise KeyError(f"Unknown sample {name!r}. Available: {', '.join(SAMPLES)}")
    return SAMPLES[name]
