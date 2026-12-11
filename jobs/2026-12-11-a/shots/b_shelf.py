# The memory shelves: a sideways dolly from the packed, colourful AGE 7 shelves to the sparse grey AGE 40 shelves.
import os
exec(open(os.path.join(ROOT, "jobs/2026-12-11-a/shots/timekit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.2, exposure=0.0)
long_shelf()
cam, tgt = camera((-4.2, -2.4, 1.7), (-3.4, 0.5, 2.25), lens=24, fstop=5.6)
key(cam, 0, loc=(-4.2, -2.4, 1.7)); key(cam, DUR, loc=(3.6, -2.6, 1.8))
key(tgt, 0, loc=(-3.4, 0.5, 2.25)); key(tgt, DUR, loc=(3.9, 0.5, 2.3))
