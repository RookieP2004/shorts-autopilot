"""2027-01-01-a script, written for the ear (method step 2). One scene = one line = one shot.
World codes: poster (Sachplakat object poster: the morning after), glass (stained-glass body window: the hormone and
the kidneys), micro (bright-field microscope: the immune alarm), versus (/versus split screen: bourbon vs vodka),
beat (the comic cut-away, no speech)."""
LINES = [
    ("poster", "Hangovers are not about *thirst*.", {}),
    ("poster", "Thirteen studies tried water.", {}),
    ("poster", "It does not *fix* a hangover.", {}),
    ("glass",  "At *midnight*, here is what the drink is doing.", {}),
    ("glass",  "It shuts off the hormone that holds your *water*.", {}),
    ("glass",  "So your kidneys dump it, and you wake up *dry*.", {}),
    ("micro",  "[slow] But the real fight starts *later*.", {"role": "reveal"}),
    ("micro",  "Then the booze runs out.", {}),
    ("micro",  "And your body sounds the *alarm*.", {}),
    ("micro",  "Your immune cells flood your blood with little *signals*.", {}),
    ("micro",  "The same kind you feel with the *flu*.", {}),
    ("micro",  "That's the ache, and the *fog*.", {}),
    ("versus", "Dark bourbon has thirty-seven times more of the extra chemicals than clear vodka does.", {}),
    ("versus", "In one test, its mornings felt *worse*.", {}),
    ("beat",   "", {}),
    ("poster", "Water fixes the thirst.", {}),
    ("poster", "Your body is still *fighting* last night.", {}),
]
