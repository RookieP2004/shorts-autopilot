"""Method step 7.1: each shot's sound cues (real recordings from assets/sfx/lib, ear-checked library takes), written as
the sidecar ../assets/shot_sNN.mp4.cues.json. Few and quiet: one effect at a time, beds end with their shot, hits in the
pauses. Nothing electronic in the Cretaceous; space gets a low hum, the reveal a low boom under the voice band."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import JOB, TIMING, FPS   # noqa: E402

D = lambda i: TIMING["scenes"][i]["dur"]
CUES = {
    "s00": [{"t": 0.0, "sfx": "wind", "gain": 0.3, "dur": D(0) - 0.1}],
    "s01": [{"t": 0.0, "sfx": "wind", "gain": 0.28, "dur": D(1) - 0.1}],
    "s02": [{"t": 0.05, "sfx": "paper", "gain": 0.45}, {"t": 0.5, "sfx": "marker", "gain": 0.3}],
    "s05": [{"t": 0.0, "sfx": "hum", "gain": 0.3, "dur": D(5) - 0.1}],
    "s06": [{"t": 0.02, "sfx": "boom", "gain": 0.55}],
    "s07": [{"t": 0.3, "sfx": "swoosh_soft", "gain": 0.45}],
    "s10": [{"t": 0.15, "sfx": "sweep", "gain": 0.45}],
    "s11": [{"t": 0.0, "sfx": "wind", "gain": 0.22, "dur": D(11) - 0.1}],
    "s12": [{"t": 0.95, "sfx": "chime", "gain": 0.3}],
    "s15": [{"t": 0.08, "sfx": "marker", "gain": 0.35}],
    "s16": [{"t": 0.0, "sfx": "wind", "gain": 0.26, "dur": D(16) - 0.1},
            {"t": 0.2, "sfx": "footsteps", "gain": 0.22, "pattern": True, "dur": 1.9}],
    "s17": [{"t": 0.0, "sfx": "wind", "gain": 0.22, "dur": D(17) - 0.1}],
}
for s, c in CUES.items():
    p = os.path.join(JOB, "assets", f"shot_{s}.mp4.cues.json")
    json.dump({"source": "2026-12-30-a shots/cues.py (library takes)", "from": None, "to": None, "cues": c},
              open(p, "w"), indent=1)
print(len(CUES), "cue files")
