RULES = {
    'mark.decision': 'background-color: #9ff0b4',
    'mark.action': 'background-color: #ffe14d',
    'mark.question': 'background-color: #ffb0d0',
    'mark': 'color: #1d2450; padding: .1em .3em; border-radius: .7em .25em .8em .3em / .35em .8em .3em .9em; box-decoration-break: clone; -webkit-box-decoration-break: clone',
    '.talk': 'background: #ffffff; color: #1d2450; padding: 1.5rem 1.75rem; border-radius: .25rem; box-shadow: 0 18px 40px -22px #1d2450',
    '.talk p': 'display: grid; grid-template-columns: 4.5rem 1fr; gap: .75rem; margin: 0; padding: .45rem 0',
    '.talk span': "font-family: 'Source Serif', Georgia, serif; font-size: 1.05rem; line-height: 1.75; grid-column: 2",
    '[data-testid="stCaptionContainer"]': 'opacity: .85',
    'textarea:disabled': '-webkit-text-fill-color: #1d2450 !important',
    '.block-container': 'max-width: 76rem; padding-top: 3rem',
    'h1': 'font-size: clamp(2.4rem, 5vw, 3.8rem) !important; font-weight: 900 !important; line-height: 1 !important'
}

PENS = {'decisions': '#9ff0b4', 'action_items': '#ffe14d', 'open_questions': '#ffb0d0'}

for key, pen in PENS.items():
    RULES[f'.st-key-{key} h3'] = f"background: {pen}; color: #1d2450; width: fit-content; padding: .15em .6em; margin-bottom: .6rem; font-weight: 800; border-radius: .7em .25em .8em .3em / .35em .8em .3em .9em"
    RULES[f'.st-key-{key} ul'] = 'margin: 0; padding: 0; list-style: none'
    RULES[f'.st-key-{key} li'] = f"margin: 0; padding-left: .9rem; border-left: .45rem solid {pen}; font-size: 1.12rem; font-weight: 650"
    RULES[f'.st-key-{key} [data-testid="stCaptionContainer"] p'] = "font-family: 'Source Serif', Georgia, serif; font-size: 1rem; line-height: 1.6; padding-left: 1.35rem"

RULES['.st-key-summary p'] = 'font-size: 1.25rem; line-height: 1.5'


def page_style() -> str:
    return '<style>\n' + '\n'.join(f'{selector} {{ {declarations} }}' for selector, declarations in RULES.items()) + '\n</style>'
