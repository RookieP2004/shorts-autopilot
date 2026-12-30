"""2026-12-30-b: story pilot "The Drowned Light", part 1 "The Cut Rope" (docs/story-days.md, docs/method.md).
A pearl diver, Lena, finds a moon pearl; Captain Brannoc cuts her rope; she sinks, the pearl lets her breathe, the deep
lights up and leads her to a drowned city whose temple shows her own face. Cliffhanger: "We've waited a hundred years."
Telling: first-person storyteller (Lena) + two characters' lines + the temple's voice.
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
LANG = {"nia": "en-gb", "brannoc": "en-gb", "deep": "en-gb"}
CARD_DUR = 1.3


SCALE = {"nia": 1.12, "brannoc": 1.25, "deep": 1.1}   # owner 12-30: the cast sounded robotic at the slow "landing" pace   # one-off: the storyteller tells it a little brisker (pace gate)


LINE_SCALE = {}


def voice(who, i=None):
    return {"voice": VOICES[who], "engine": "delivery", "lang": LANG[who],
            "delivery_scale": LINE_SCALE.get(i, SCALE[who])}


def base(i):
    w, who, say, extra = LINES[i]
    if w == "card":
        return {"dur": CARD_DUR, "captions": False}
    return {**P, "say": say, "voice": voice(who, i), **extra}


if TIMING:
    S = [{**base(i), "layers": [{"type": "rect", "x": 0.5, "y": 0.5, "w": 1, "h": 1, "color": "#222"}]}
         for i in range(len(LINES))]
    job = {"id": ID, "title": "timing pass", "speaker": "ved", "privacy": "private", "scenes": S, "meta": {}}
    json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
    print("timing job:", len(S), "scenes")
    sys.exit()


def shot(i):
    return {"type": "video", "path": A + f"shot_s{i:02d}.mp4", "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none"}


# Ved's cameo (story-days 2.5): a net-mender walking along the harbour wall on the shadow screen, small, side view,
# in ink like the cloth around him; never speaks, never near Lena or the crew.
CAMEO = {"type": "character", "id": "ved", "pose": "idle", "x": 0.07, "y": 0.505, "h": 0.15, "enter": "none",
         "view": "side", "style": "ink", "talk": False, "acting": "none", "ground": True, "allow_outside_safe": True,
         "keys": [{"t": 0, "x": 0.04, "y": 0.505, "scale": 1.0}, {"t": 2.2, "x": 0.17, "y": 0.505, "scale": 1.0, "walk": True}]}
HUD = {"type": "hud", "label": "measured: Monterey Bay, 2017", "x": 0.5, "y": 0.165, "at": 0.4, "until": 1.55, "enter": "pop",
       "sfx": "click", "sfx_gain": 0.3, "tone": "gold", "text": "76% GLOW", "indian": False}
EXTRA = {1: [CAMEO], 14: [HUD]}
TRANS = {9: "luma"}          # the lamps go out on the shadow screen; the deep comes up out of the dark
CAP_Y = {10: 0.84}
TIM = json.load(open(J + "timing.json"))["scenes"]
S = []
for i in range(len(LINES)):
    sc = {**base(i), "caption_y": CAP_Y.get(i, 0.8), "layers": [shot(i)] + EXTRA.get(i, [])}
    if i:
        sc["transition"] = TRANS.get(i, "auto")
    zin = i % 2 == 0                                  # every shot drifts a little on top of its own move
    zk = 0.05 if LINES[i][0] == "shadow" else 0.10
    sc["camera"] = {"keys": [{"t": 0, "zoom": 1.0 if zin else 1.0 + zk, "focus": [0.5, 0.5]},
                             {"t": max(1.0, TIM[i]["dur"]), "zoom": 1.0 + zk if zin else 1.0,
                              "focus": [0.5 + (0.015 if zin else -0.015), 0.49 if zin else 0.51]}]}
    if i == 1:
        sc["treat"] = {"type": "riso", "amount": 0.22}
    S.append(sc)

SRC = ["https://www.nature.com/articles/srep45750",
       "https://www.mbari.org/?p=86796",
       "https://education.nationalgeographic.org/resource/bioluminescence/"]
job = {"id": ID, "title": "My own crew cut my rope. The deep remembered my face 🌊",
       "description": "The day Lena found the moon pearl, her own crew cut her rope. She sank past the sunlight into "
                      "the black... and the dark lit up.\n\n"
                      "The Drowned Light, Part 1: an original story told in two worlds, a lamp-lit shadow play for the "
                      "sea above and living points of light for the deep. One true thing in it: in the open ocean "
                      "about three in four animals make their own light (Martini & Haddock, Scientific Reports, 2017, "
                      "MBARI), a chemical 'cold light' that burns without fire. The pearl, the city and the face are "
                      "the story's own.\n\n"
                      "Who has been waiting for her for a hundred years? Tell us your guess in the comments.\n\n"
                      "The Drowned Light · Part 1 · Part 2 tomorrow.",
       "tags": ["story", "animated story", "shadow puppet", "pearl diver", "deep sea", "bioluminescence",
                "ocean story", "mystery", "cliffhanger", "the drowned light", "part 1", "short film"],
       "hashtags": ["#story", "#animation"],
       "instagram": {"hashtags": ["#animation", "#shortstory", "#deepsea", "#bioluminescence", "#storytime"]},
       "meta": {"format": "story-pilot", "series": "the-drowned-light", "episode": 1,
                "topic": "story pilot 'The Drowned Light' part 1: pearl diver Lena finds the moon pearl, Captain "
                         "Brannoc cuts her rope, the pearl lets her breathe, the deep lights up (3 in 4 open-ocean "
                         "animals glow, Martini & Haddock 2017; cold chemical light) and leads her to a drowned city "
                         "whose temple shows her own face: 'You came back, Lena. We've waited a hundred years.'",
                "hook": "danger line (betrayal) in the first second",
                "idea_source": "story day (Wednesday pilot, docs/story-days.md): original myth-like tale built to "
                               "continue, a betrayal + a mystery that ends on a cliffhanger",
                "lane": "story (Wednesday pilot)", "role": "cameo: net-mender on the harbour wall",
                "explain": "story: first-person storyteller + two characters' lines + the temple's voice",
                "role_visual": "Ved walks the harbour wall behind the Gull as a net-mender, in ink on the shadow "
                               "cloth (scene 1, ~2 s)",
                "styles": ["lemo:shadow-puppet", "lemo:firefly-pointillism", "treat:riso (cameo scene, light)"],
                "characters": ["lena (narrator)", "brannoc", "the deep", "ved (cameo)"],
                "voices": {"lena": "bf_lily:0.6,af_nova:0.4", "brannoc": "bm_george", "the deep": "af_kore"},
                "no_cast": "a story film with its own puppets and characters (story-days rules): no townspeople",
                "overrides": "one-off: the storyteller's delivery_scale 1.12 and the cast's 1.25 / 1.1 (lifting the slow 'landing' pace to a natural x1.0 / x0.88; the pace gate's "
                             "2.6 words/s); the deep world keeps a dim teal water column (the dark-frame gate); house grade off (the two lemo looks carry their own grade; the grade crushed the deep to black); max_duration 60 for this story film (story-days: episodes are 45-60 s)",
                "sources": SRC,
                "humour": {"trend": "none (story film)", "beat": "none", "scene": None},
                "claims": [{"claim": "about three in four animals in the open ocean (Monterey Bay, surface to 3,900 m) "
                                     "make their own light", "tag": "PROVEN", "source": SRC[0]},
                           {"claim": "bioluminescence is a chemical reaction that makes light with very little heat",
                            "tag": "PROVEN", "source": SRC[2]}]},
       "thumbnail": {"at": 2.6, "title": "THEY CUT *MY ROPE*", "title_y": 0.16, "title_size": 150, "max_w": 0.92},
       "music": {"volume": 0.11}, "style_override": {"max_duration": 60, "grade": {"enabled": False}}, "privacy": "public", "speaker": "ved", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
