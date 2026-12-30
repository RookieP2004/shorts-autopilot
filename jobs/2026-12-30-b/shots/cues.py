"""Method step 7.1 / story-days 5-8: each shot's sound cues (real recordings from assets/sfx/lib, ear-checked library
takes), written as the sidecar ../assets/shot_sNN.mp4.cues.json. Sound builds the world: wind over the sea, the dive,
the knife, one hit on the cut into "With one cut", the splash, bubbles, her heartbeat, a chime for the pearl, a sweep as
the dark lights up, a low boom under the reveal. One effect at a time; beds end with their shot."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import JOB, TIMING   # noqa: E402

D = lambda i: TIMING["scenes"][i]["dur"]
CUES = {
    "s00": [{"t": 0.0, "sfx": "wind", "gain": 0.26, "dur": D(0) - 0.1}],
    "s01": [{"t": 0.0, "sfx": "wind", "gain": 0.24, "dur": D(1) - 0.1}],
    "s02": [{"t": 0.0, "sfx": "crowd", "gain": 0.14, "dur": D(2) - 0.1}],
    "s03": [{"t": 0.05, "sfx": "splash", "gain": 0.4}, {"t": 0.8, "sfx": "bubbles", "gain": 0.22}],
    "s04": [{"t": 2.3, "sfx": "chime", "gain": 0.22}],
    "s07": [{"t": 0.15, "sfx": "slide", "gain": 0.35}, {"t": D(7) - 0.06, "sfx": "hit", "gain": 0.5}],
    "s08": [{"t": 0.9, "sfx": "splash", "gain": 0.3}],
    "s09": [{"t": 0.0, "sfx": "bubbles", "gain": 0.25}],
    "s10": [{"t": 0.0, "sfx": "bubbles", "gain": 0.2}],
    "s11": [{"t": 0.2, "sfx": "heartbeat", "gain": 0.4, "pattern": True, "dur": D(11) - 0.3}],
    "s12": [{"t": 1.7, "sfx": "chime", "gain": 0.3}],
    "s13": [{"t": 1.18, "sfx": "sweep", "gain": 0.35}],
    "s18": [{"t": 0.0, "sfx": "swoosh_soft", "gain": 0.3}],
    "s20": [{"t": 0.02, "sfx": "boom", "gain": 0.5}],
}
for s, c in CUES.items():
    p = os.path.join(JOB, "assets", f"shot_{s}.mp4.cues.json")
    json.dump({"source": "2026-12-30-b shots/cues.py (library takes)", "from": None, "to": None, "cues": c},
              open(p, "w"), indent=1)
print(len(CUES), "cue files")
