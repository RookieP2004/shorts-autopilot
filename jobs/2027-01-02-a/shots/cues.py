"""Method step 7.1: each shot's sound cues (real recordings from assets/sfx/lib, ear-checked library takes), written as
the sidecar ../assets/shot_sNN.mp4.cues.json. Few and quiet: one effect at a time, beds end with their shot, hits in the
pauses. The pop-up book: paper folds and page turns; the chalkboard: chalk marks as a pattern; the gym: footsteps and a
low room crowd; the grey room: a cold TV hum."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import JOB, TIMING   # noqa: E402

D = lambda i: TIMING["scenes"][i]["dur"]
CUES = {
    "s00": [{"t": 0.2, "sfx": "paper", "gain": 0.4}, {"t": 1.9, "sfx": "pop", "gain": 0.3}],
    "s01": [{"t": 1.75, "sfx": "marker", "gain": 0.28, "pattern": True, "dur": 0.5}],
    "s02": [{"t": 0.0, "sfx": "crowd", "gain": 0.13, "dur": D(2) - 0.1}, {"t": 0.2, "sfx": "door", "gain": 0.25}],
    "s03": [{"t": 0.0, "sfx": "crowd", "gain": 0.15, "dur": D(3) - 0.1}, {"t": 0.2, "sfx": "footsteps", "gain": 0.2, "pattern": True, "dur": 1.6}],
    "s04": [{"t": 0.05, "sfx": "paper", "gain": 0.35}, {"t": 1.0, "sfx": "paper", "gain": 0.3}, {"t": 1.95, "sfx": "paper", "gain": 0.3}],
    "s05": [{"t": 0.4, "sfx": "slide", "gain": 0.3}, {"t": 1.5, "sfx": "pop", "gain": 0.3}],
    "s06": [{"t": 0.3, "sfx": "footsteps", "gain": 0.18, "pattern": True, "dur": 1.6}],
    "s07": [{"t": 0.0, "sfx": "hum", "gain": 0.16, "dur": D(7) - 0.1}],
    "s08": [{"t": 1.9, "sfx": "marker", "gain": 0.26, "pattern": True, "dur": 0.6}],
    "s09": [{"t": 0.15, "sfx": "tick", "gain": 0.25}, {"t": 1.6, "sfx": "marker", "gain": 0.26}],
    "s10": [{"t": 0.05, "sfx": "tick", "gain": 0.25}, {"t": 1.6, "sfx": "marker", "gain": 0.26}],
    "s11": [{"t": 1.2, "sfx": "tick", "gain": 0.22}, {"t": 2.95, "sfx": "marker", "gain": 0.26, "pattern": True, "dur": 0.4}],
    "s13": [{"t": 0.1, "sfx": "paper", "gain": 0.35}, {"t": 1.2, "sfx": "paper", "gain": 0.28}],
    "s14": [{"t": 0.2, "sfx": "pop", "gain": 0.25}, {"t": 0.9, "sfx": "pop", "gain": 0.22}],
}
for s, c in CUES.items():
    p = os.path.join(JOB, "assets", f"shot_{s}.mp4.cues.json")
    json.dump({"source": "2027-01-02-a shots/cues.py (library takes)", "from": None, "to": None, "cues": c},
              open(p, "w"), indent=1)
print(len(CUES), "cue files")
