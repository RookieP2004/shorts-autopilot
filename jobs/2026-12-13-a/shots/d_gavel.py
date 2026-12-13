# Verdict: close on the bench; the gavel lifts and slams down on the sound block, a small bounce.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-13-a/shots/courtkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=-0.25)
gv, _ph = courtroom(giant_phone=False)
gv.location = (0.42, 2.56, 1.51)
def g(t, ax, ease="EASE_IN_OUT"):
    key(gv, t, rot=(ax, 0, -60), ease=ease)
g(0, 0); g(0.25, 0); g(0.75, 55); g(0.98, 0, "EASE_IN"); g(1.1, 7, "EASE_OUT"); g(1.24, 0, "EASE_IN"); g(DUR, 0)
cam, tgt = camera((1.35, 1.85, 1.68), (0.68, 2.72, 1.5), lens=34, fstop=2.8)
key(cam, 0, loc=(1.45, 1.75, 1.72)); key(cam, DUR, loc=(1.2, 2.0, 1.62))
key(tgt, 0, loc=(0.66, 2.72, 1.52)); key(tgt, DUR, loc=(0.7, 2.74, 1.5))
