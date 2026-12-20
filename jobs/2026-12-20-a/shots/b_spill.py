# The spill: the bow dips (the whole model tilts bow-down), the six flooded compartments rise above their short walls and
# the water pours over each wall top into the next room, one after another.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-20-a/shots/shipkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=-0.25)
h = hall()
r = h["root"]
key(r, 0, loc=HULL_AT, rot=(0, 0, 0))
key(r, DUR, loc=(HULL_AT[0], HULL_AT[1], HULL_AT[2] - 0.06), rot=(0, 7, 0), ease="EASE_IN_OUT")
for i in range(6):
    o = h["water"][i]
    o.scale = (1, 1, 0.37); o.location.z = 0.37 / 2 + 0.012
for i, o in enumerate(h["water"]):
    key(o, 0, rot=(0, 0, 0)); key(o, DUR, rot=(0, -7, 0), ease="EASE_IN_OUT")
spill_on(h, 5, 0.2, 1.2)
flood(h, 6, 0.35, 1.3, 0.37)
spill_on(h, 6, 1.2, 2.2)
flood(h, 7, 1.35, 2.3, 0.37)
spill_on(h, 7, 2.2, 3.2)
flood(h, 8, 2.35, 3.3, 0.37)
spill_on(h, 8, 3.2, 4.4)
flood(h, 9, 3.35, 4.3, 0.3)
cam, tgt = camera((0.9, -0.25, 1.5), (0.45, 1.6, 1.1), lens=21, fstop=7.0)
key(cam, 0, loc=(0.95, -0.25, 1.52)); key(cam, DUR, loc=(0.35, 0.15, 1.42))
key(tgt, 0, loc=(0.5, 1.6, 1.1)); key(tgt, DUR, loc=(0.1, 1.6, 1.1))
