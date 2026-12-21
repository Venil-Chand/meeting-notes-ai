SAMPLES = {
    "Pricing check-in": '''Alex: "Maybe we should redesign the website."
Priya: "I'll check the pricing page by Friday."
Alex: "Let's decide about the redesign after that."''',
    "Launch planning": '''Jordan: "We need to finalize the launch date."
Casey: "The marketing assets are ready for Tuesday."
Jordan: "Great, let's schedule the press release then."''',
    "Support rota": '''Morgan: "Who is covering the night shift this week?"
Riley: "I can take Monday and Wednesday."
Quinn: "I'll handle Thursday through Saturday."''',
    "Office move": '''Sam: "We need to find a new location for the team."
Taylor: "The Harbour Street office has space available."
Jordan: "We agreed to move to the Harbour Street office in March."''',
}


def sample_names():
    return list(SAMPLES)


def get_sample(name):
    if name not in SAMPLES:
        raise KeyError(f"Unknown sample {name!r}. Available: {', '.join(SAMPLES)}")
    return SAMPLES[name]
