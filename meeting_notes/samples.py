SAMPLES = {
    "Pricing check-in": '''Alex: "Maybe we should redesign the website."
Priya: "I'll check the pricing page by Friday."
Alex: "Let's decide about the redesign after that."''',
    "Launch planning": '''Jordan: "We need to finalize the launch date."
Sam: "I can get the marketing assets ready by next week."
Taylor: "Let's schedule a review meeting for Monday."''',
    "Support rota": '''Casey: "Who is covering the evening shift this month?"
Morgan: "I'll take the first two weeks."
Riley: "I'll handle the second half of the month."''',
    "Office move": '''Jordan: "We need to finalize the office location."
Sam: "The Harbour Street site looks perfect for our team."
Taylor: "We agreed to move to the Harbour Street office in March."'''
}


def get_sample(name: str) -> str:
    if name not in SAMPLES:
        available = ", ".join(SAMPLES)
        raise KeyError(f"Unknown sample {name!r}. Available: {available}")
    return SAMPLES[name]


def sample_names():
    return list(SAMPLES)
