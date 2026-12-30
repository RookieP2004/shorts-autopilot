"""2026-12-30-b script (story pilot, "The Drowned Light" part 1), written for the ear (method step 2, story-days 2).
One scene = one line = one shot. Entry: (world, who, say, extra). World: shadow (lamp-lit shadow play: the sea above,
the people), deep (firefly pointillism: the deep, the light-makers), card (title / end card, no speech).
who: nia = Lena (narrator, first person, and her spoken line), brannoc (the captain), deep (the temple's voice)."""
VOICES = {"nia": "bf_lily:0.6,af_nova:0.4", "brannoc": "am_onyx", "deep": "bf_emma:0.5,af_river:0.5"}

LINES = [
    ("shadow", "nia",     "The day I found the moon pearl, my own crew cut me loose.", {}),
    ("shadow", "nia",     "I was the youngest diver on the *Gull*.", {}),
    ("shadow", "nia",     "And never, ever lucky.", {}),
    ("shadow", "nia",     "Nobody on that boat expected me to find anything.", {}),
    ("shadow", "nia",     "Then my hand closed on something *warm*.", {}),
    ("shadow", "brannoc", "Give it here, girl. Now.", {}),
    ("shadow", "nia",     "I found it. It's *mine*.", {}),
    ("shadow", "brannoc", "Then keep it... down there.", {}),
    ("shadow", "nia",     "With one cut, the ocean *took* me.", {}),
    ("deep",   "nia",     "I sank past the sunlight, into the black.", {}),
    ("deep",   "nia",     "My chest was on fire.", {}),
    ("deep",   "nia",     "I counted my last heartbeats.", {}),
    ("deep",   "nia",     "Then the pearl went warm... and I could *breathe*.", {}),
    ("deep",   "nia",     "[slow] And the dark... lit up.", {"role": "reveal"}),
    ("deep",   "nia",     "Down here, three of every four creatures make their own light.", {}),
    ("deep",   "nia",     "Cold light.", {}),
    ("deep",   "nia",     "Chemistry, burning without fire.", {}),
    ("deep",   "nia",     "And every one of them was swimming the same way.", {}),
    ("deep",   "nia",     "Toward a city at the bottom of the sea.", {}),
    ("deep",   "nia",     "In its temple, a face of light was waiting.", {}),
    ("deep",   "nia",     "[slow] It was *my* face.", {"role": "reveal"}),
    ("deep",   "deep",    "You're late, Lena.", {}),
    ("deep",   "deep",    "We've waited a hundred years.", {}),
]
