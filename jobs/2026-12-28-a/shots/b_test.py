# The doorway test (illustrative reconstruction of Radvansky's set-up): in inventor Ved's workshop the camera glides low
# from the start table with the red box, through the free-standing test door, to the end table with the blue box.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-28-a/shots/doorkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=-0.2)
door, b1, b2 = workshop(door_angle=72)
cam, tgt = camera((-1.9, -0.6, 1.35), (0.2, 1.0, 1.1), lens=22, fstop=5.0)
key(cam, 0, loc=(-1.9, -0.5, 1.4)); key(cam, DUR * 0.5, loc=(-0.2, 0.55, 1.3), ease="LINEAR"); key(cam, DUR, loc=(0.85, 0.35, 1.35))
key(tgt, 0, loc=(0.2, 1.0, 1.1)); key(tgt, DUR * 0.5, loc=(1.2, 1.1, 1.05), ease="LINEAR"); key(tgt, DUR, loc=(2.0, 1.0, 0.9))
