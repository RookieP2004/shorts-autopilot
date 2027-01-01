"""Method step 7.1: each shot's sound cues (real recordings from assets/sfx/lib, ear-checked library takes), written as
the sidecar ../assets/shot_sNN.mp4.cues.json. Few and quiet: one effect at a time, beds end with their shot, hits in the
pauses. Morning room: paper, a pour; the glass window: a low hum and a chime at midnight; the slide: a heartbeat bed
under the alarm; the split: a soft rain bed on the bourbon morning."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import JOB, TIMING   # noqa: E402

D = lambda i: TIMING["scenes"][i]["dur"]
CUES = {
    "s01": [{"t": 0.05, "sfx": "paper", "gain": 0.45}],
    "s02": [{"t": 0.1, "sfx": "bubbles", "gain": 0.3}, {"t": 1.2, "sfx": "marker", "gain": 0.35}],
    "s03": [{"t": 0.0, "sfx": "hum", "gain": 0.22, "dur": D(3) - 0.1}, {"t": 2.1, "sfx": "chime", "gain": 0.3}],
    "s05": [{"t": 0.3, "sfx": "splash", "gain": 0.25}],
    "s06": [{"t": 0.02, "sfx": "boom", "gain": 0.5}],
    "s08": [{"t": 0.0, "sfx": "heartbeat", "gain": 0.3, "dur": D(8) - 0.1}],
    "s09": [{"t": 0.0, "sfx": "heartbeat", "gain": 0.26, "dur": D(9) - 0.1}],
    "s12": [{"t": 0.5, "sfx": "tick", "gain": 0.3}],
    "s13": [{"t": 0.0, "sfx": "rain", "gain": 0.22, "dur": D(13) - 0.1}],
    "s15": [{"t": 0.2, "sfx": "splash", "gain": 0.3}],
    "s16": [{"t": 0.2, "sfx": "footsteps", "gain": 0.22, "pattern": True, "dur": 2.0}],
}
for s, c in CUES.items():
    p = os.path.join(JOB, "assets", f"shot_{s}.mp4.cues.json")
    json.dump({"source": "2027-01-01-a shots/cues.py (library takes)", "from": None, "to": None, "cues": c},
              open(p, "w"), indent=1)
print(len(CUES), "cue files")
