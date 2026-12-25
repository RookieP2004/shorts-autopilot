# Clue two: close on the brass orrery; Earth laps the glowing sun while the camera arcs round the table.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-25-a/shots/sofakit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=-0.4)
piv, earth = living_room()
key(piv, 0, rot=(0, 0, -60), ease="LINEAR"); key(piv, DUR, rot=(0, 0, -60 + 70 * DUR), ease="LINEAR")
spin(earth, 200)
cam, tgt = camera((0.2, 0.25, 0.95), (0.72, 1.02, 0.65), lens=28, fstop=4.0)
key(cam, 0, loc=(0.2, 0.25, 0.95)); key(cam, DUR, loc=(1.25, 0.3, 0.88))
key(tgt, 0, loc=(0.74, 1.02, 0.65)); key(tgt, DUR, loc=(0.76, 1.04, 0.66))
