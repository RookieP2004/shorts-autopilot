# Hook: low skim down lane 3 from behind the starting blocks, rising towards the FINISH arch and the SPRINT vs MARATHON board.
import os
exec(open(os.path.join(ROOT, "jobs/2026-12-10-a/shots/trackkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.2, exposure=0.05)
track_stadium()
cam, tgt = camera((-0.6, -4.0, 0.35), (-0.6, 8.0, 0.3), lens=22, fstop=5.6)
key(cam, 0, loc=(-0.6, -4.0, 0.35)); key(cam, DUR, loc=(0.2, 14.0, 2.0))
key(tgt, 0, loc=(-0.6, 8.0, 0.3)); key(tgt, DUR, loc=(0.6, 32.0, 3.6))
