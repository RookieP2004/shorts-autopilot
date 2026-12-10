# Fast twitch: a fast low dolly out of the blocks down lane 4 (the burst), finish arch rushing closer.
import os
exec(open(os.path.join(ROOT, "jobs/2026-12-10-a/shots/trackkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.2, exposure=0.05)
track_stadium()
cam, tgt = camera((1.0, -0.6, 0.45), (1.0, 20.0, 1.0), lens=20, fstop=5.6)
key(cam, 0, loc=(1.0, -0.6, 0.45), ease="EASE_IN"); key(cam, DUR, loc=(1.0, 20.0, 0.9), ease="EASE_IN")
key(tgt, 0, loc=(0.6, 20.0, 0.8)); key(tgt, DUR, loc=(0.3, 32.0, 3.2))
