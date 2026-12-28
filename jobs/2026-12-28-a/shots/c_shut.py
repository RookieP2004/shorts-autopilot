# "File the old one away": from inside the kitchen, the door swings shut on the warm living room (our own set).
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-28-a/shots/doorkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=-0.3)
piv = home_set(door_angle=82)
key(piv, 0, rot=(0, 0, -82)); key(piv, 0.5, rot=(0, 0, -82)); key(piv, DUR * 0.8, rot=(0, 0, -1), ease="EASE_IN"); key(piv, DUR, rot=(0, 0, 0))
cam, tgt = camera((-1.4, 5.6, 1.5), (-0.95, 3.0, 1.15), lens=24, fstop=5.0)
key(cam, 0, loc=(-1.5, 5.8, 1.55)); key(cam, DUR, loc=(-1.1, 4.6, 1.45))
key(tgt, 0, loc=(-0.95, 3.0, 1.15)); key(tgt, DUR, loc=(-0.95, 3.0, 1.1))
