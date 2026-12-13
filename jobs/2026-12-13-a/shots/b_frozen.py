# "Your phone pauses it in memory": a glide down the phone's memory hall, shelves of app blocks under frost (paused),
# cool light, the MEMORY / PAUSED APPS sign ahead (illustrative inside-the-phone world).
import os
exec(open(os.path.join(ROOT, "jobs/2026-12-13-a/shots/courtkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.4, exposure=0.0)
memory_hall(length=16.0)
cam, tgt = camera((0.0, -0.8, 1.7), (0.0, 8.0, 1.6), lens=20, fstop=5.6)
key(cam, 0, loc=(0.3, -1.0, 1.9)); key(cam, DUR, loc=(-0.2, 3.2, 1.35))
key(tgt, 0, loc=(-0.4, 8.0, 1.9)); key(tgt, DUR, loc=(0.6, 9.0, 1.5))
