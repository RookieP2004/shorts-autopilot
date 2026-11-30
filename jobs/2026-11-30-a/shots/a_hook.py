# Hook: crane down over the training pool past the lane ropes to the freediver floating face down, the giant
# BREATH HOLD 29:03 scoreboard rising behind him.
import os
exec(open(os.path.join(ROOT, "jobs/2026-11-30-a/shots/poolkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=0.05)
pool_hall()
console()
cam, tgt = camera((1.0, -3.0, 6.5), (3.3, 7.0, 0.0), lens=24, fstop=5.6)
key(cam, 0, loc=(0.6, -3.5, 6.8)); key(cam, DUR, loc=(1.9, 2.2, 1.5))
key(tgt, 0, loc=(3.3, 6.5, -0.2)); key(tgt, DUR, loc=(3.1, 12.0, 3.2))
