# Hook: a slow crane down through the Christmas living room to the sofa and the coffee-table orrery (its Earth turning).
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-25-a/shots/sofakit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=-0.4)
piv, earth = living_room()
spin(piv, 40); spin(earth, 120)
cam, tgt = camera((2.2, -3.8, 2.5), (0.4, 2.2, 1.0), lens=21, fstop=8.0)
key(cam, 0, loc=(2.2, -3.8, 2.5)); key(cam, DUR, loc=(1.2, -1.5, 1.35))
key(tgt, 0, loc=(0.4, 2.2, 1.0)); key(tgt, DUR, loc=(0.8, 1.6, 0.85))
