# Hook: a low glide across the glossy quiz stage, between podiums A/B/C, rising to the giant SPOT THE FAKE screen.
import os
exec(open(os.path.join(ROOT, "jobs/2026-11-29-c/shots/shopkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=0.1)
full_stage()
cam, tgt = camera((0.6, -6.0, 0.45), (0.0, 6.0, 2.0), lens=22, fstop=5.6)
key(cam, 0, loc=(0.9, -6.4, 0.42)); key(cam, DUR, loc=(0.0, -0.2, 1.75))
key(tgt, 0, loc=(0.2, 6.0, 1.6)); key(tgt, DUR, loc=(0.0, 5.9, 3.0))
