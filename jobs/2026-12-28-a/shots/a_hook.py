# Hook: the camera walks from the Christmas living room straight through the doorway into the bright kitchen and drifts
# toward the open cutlery drawer, as if you just got up for something. Our own set.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-28-a/shots/doorkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=-0.3)
home_set(door_angle=82)
cam, tgt = camera((-0.2, -0.9, 1.6), (-0.95, 3.6, 1.35), lens=22, fstop=6.0)
key(cam, 0, loc=(-0.3, -0.9, 1.6)); key(cam, DUR * 0.55, loc=(-0.95, 2.7, 1.55), ease="LINEAR"); key(cam, DUR, loc=(-1.2, 4.6, 1.5))
key(tgt, 0, loc=(-0.95, 3.6, 1.35)); key(tgt, DUR * 0.55, loc=(-1.05, 6.0, 1.2), ease="LINEAR"); key(tgt, DUR, loc=(-1.3, 6.4, 0.9))
