# The life cake at age five: five slices, one year = one slice; the gold slice slides out and lifts as the camera circles.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-11-a/shots/timekit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=0.0)
cake_stage()
hero, roots = life_cake(5, 0)
for r in roots:
    r.rotation_euler = (0, 0, math.radians(-126))      # the gold slice faces the camera
key(hero, 0, loc=(0, 0, 0), rot=(0, 0, -126)); key(hero, 0.7, loc=(0, 0, 0), rot=(0, 0, -126))
key(hero, 1.9, loc=(0.1, -0.8, 0.35), rot=(0, 0, -126))
key(hero, DUR, loc=(0.12, -0.92, 0.42), rot=(0, 0, -116))
cam, tgt = camera((-1.2, -4.4, 3.2), (0.2, 0.0, 0.35), lens=40, fstop=4.0)
key(cam, 0, loc=(-1.6, -4.4, 3.2)); key(cam, DUR, loc=(1.2, -3.6, 2.4))
