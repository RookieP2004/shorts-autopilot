# The smooth flight: the camera glides down the aisle to a tray table; the cola sits perfectly still while the clouds
# stream past the window at cruise.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-25-a/shots/sofakit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=-0.4)
grp = cabin()
key(grp, 0, loc=(0, 0, 0), ease="LINEAR"); key(grp, DUR, loc=(0, -2.6 * DUR, 0), ease="LINEAR")
cam, tgt = camera((0.12, 1.45, 1.6), (1.05, 0.9, 0.95), lens=26, fstop=4.0)
key(cam, 0, loc=(0.12, 1.45, 1.6)); key(cam, DUR, loc=(0.3, 1.22, 1.15))
key(tgt, 0, loc=(1.05, 0.85, 1.0)); key(tgt, DUR, loc=(1.04, 0.95, 0.9))
