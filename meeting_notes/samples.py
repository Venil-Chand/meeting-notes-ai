SAMPLES = {
    "Pricing check-in": '''Alex: "Maybe we should redesign the website."
Priya: "I'll check the pricing page by Friday."
Alex: "Let's decide about the redesign after that."''',
    "Launch planning": '''Jordan: "We need to finalize the marketing assets."
Sam: "I will draft the press release today."
Taylor: "Let's review the assets before the launch."''',
    "Support rota": '''Casey: "Who is covering the night shift?"
Morgan: "I can take Tuesday and Thursday."
Riley: "I'll handle Monday and Wednesday."'''
}

def sample_names():
    return list(SAMPLES)

def get_sample(name):
    if name not in SAMPLES:
        raise KeyError(f"Unknown sample {name!r}. Available: {', '.join(SAMPLES)}")
    return SAMPLES[name]
