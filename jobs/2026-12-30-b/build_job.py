"""2026-12-30-b: story pilot "The Drowned Light", part 1 "The Cut Rope" (docs/story-days.md, docs/method.md).
A pearl diver, Mira, finds a moon pearl; Captain Brannoc cuts her rope; she sinks, the pearl lets her breathe, the deep
lights up and leads her to a drowned city whose temple shows her own face. Cliffhanger: "We've waited a hundred years."
Telling: first-person storyteller (Mira) + two characters' lines + the temple's voice.
Styles (never used by the channel, `python -m autopilot.story styles`):
  - lemo:shadow-puppet        -> the world above (the people, the boat, the betrayal): translucent dyed-hide puppets
                                 on a lamp-lit cloth; the violence is a shadow and a cut rope, never shown on a body.
  - lemo:firefly-pointillism  -> the deep (the light-makers): every creature, the city and the face are glowing points.
  The style change happens on the story change: the rope is cut and she falls off the screen into the dark.
Ved's cameo (story-days 2.5): a net-mender walking along the harbour wall behind the Gull in scene 2, small, in ink
on the shadow cloth; never speaks, never touches the story's characters.
Facts (checked 2026-12-30), used only where they serve the story (story-days 2.6):
- Martini & Haddock, Scientific Reports 7:45750 (2017), MBARI: 76% of the animals observed in Monterey Bay from the
  surface to 3,900 m were bioluminescent ("three of every four").
- Bioluminescence is a chemical reaction (a luciferin oxidised with a luciferase enzyme) that makes light with almost
  no heat ("cold light"). The moon pearl, the breathing and the city are the story's invention.
Usage: python jobs/2026-12-30-b/build_job.py --timing   (voice pass: no pictures)
       python jobs/2026-12-30-b/build_job.py            (the edit: every scene gets its rendered shot)
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES, VOICES

ID = "2026-12-30-b"
J = f"jobs/{ID}/"
A = J + "assets/"
TIMING = "--timing" in sys.argv
P = dict(pad=0.12, lead=0.04)
LANG = {"nia": "en-gb", "brannoc": "en-us", "deep": "en-gb"}
CARD_DUR = 1.3


SCALE = {"nia": 1.12, "brannoc": 1.15, "deep": 1.0}   # one-off: the storyteller tells it a little brisker (pace gate)


def voice(who):
    return {"voice": VOICES[who], "engine": "delivery", "lang": LANG[who], "delivery_scale": SCALE[who]}


def base(i):
    w, who, say, extra = LINES[i]
    if w == "card":
        return {"dur": CARD_DUR, "captions": False}
    return {**P, "say": say, "voice": voice(who), **extra}


if TIMING:
    S = [{**base(i), "layers": [{"type": "rect", "x": 0.5, "y": 0.5, "w": 1, "h": 1, "color": "#222"}]}
         for i in range(len(LINES))]
    job = {"id": ID, "title": "timing pass", "speaker": "ved", "privacy": "private", "scenes": S, "meta": {}}
    json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
    print("timing job:", len(S), "scenes")
    sys.exit()
