from meeting_notes.summary_checks import overstated


def test_overstated_decided_redesign():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nAlex: "Let\'s decide about the redesign after that."'
    assert overstated("The team decided to redesign the website.", t) == ["The team decided to redesign the website."]


def test_overstated_no_decision():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nAlex: "Let\'s decide about the redesign after that."'
    assert overstated("Alex suggested a website redesign; no decision yet.", t) == []


def test_overstated_will_check():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nAlex: "Let\'s decide about the redesign after that."'
    assert overstated("Priya will check the pricing page by Friday.", t) == []


def test_overstated_undecided():
    t = 'Alex: "Maybe we should redesign the website."\nPriya: "I\'ll check the pricing page by Friday."\nAlex: "Let\'s decide about the redesign after that."'
    assert overstated("The team is still undecided about the website redesign.", t) == [], "undecided is not the word decided"
