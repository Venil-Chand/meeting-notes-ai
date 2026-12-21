SAMPLES = {
    "Pricing check-in": '''Alex: "Maybe we should redesign the website."
Priya: "I'll check the pricing page by Friday."
Alex: "Let's decide about the redesign after that."''',
    "Launch planning": '''Jordan: "The marketing assets are ready."
Sam: "We need to schedule the press release for next Tuesday."
Taylor: "I will draft the email blast while Jordan prepares the slides."''',
    "Support rota": '''Casey: "Who is covering the night shift this week?"
Morgan: "I can take Monday and Wednesday if needed."
Riley: "Let's rotate so everyone gets a break every two weeks."''',
    "Office move": '''Jordan: "We agreed to move to the Harbour Street office in March."
Sam: "That sounds good for the team."
Taylor: "I'll update the calendar invite."''',
}


def sample_names():
    return list(SAMPLES)


def get_sample(name):
    if name not in SAMPLES:
        raise KeyError(f"Unknown sample {name!r}. Available: {', '.join(SAMPLES)}")
    return SAMPLES[name]
