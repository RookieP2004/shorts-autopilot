# "Cold water on your face": a low skim just above the water, from ahead of the diver, gliding in to his face down in
# the cold water, lane ropes sliding past.
import os
exec(open(os.path.join(ROOT, "jobs/2026-11-30-a/shots/poolkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=0.05)
pool_hall()
cam, tgt = camera((4.6, 11.5, 0.35), (3.3, 6.86, -0.1), lens=28, fstop=3.2)
key(cam, 0, loc=(4.9, 12.0, 0.4)); key(cam, DUR, loc=(3.9, 8.6, 0.28))
key(tgt, 0, loc=(3.3, 6.4, -0.12)); key(tgt, DUR, loc=(3.3, 6.85, -0.1))
# v2: front wall
