# The short walls: the camera glides low along the cutaway, just above the waterline (a glowing red line on the hull
# wall), past wall tops that end only a little above it, open to the deck above.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-20-a/shots/shipkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=-0.25)
h = hall()
ln = box((2.7, 0.004, 0.008), (1.42, h["Wd"] / 2 - 0.02, h["wl"]), material=M("wline", "#ff3b2e", emit="#ff3b2e", emit_strength=4.0), bevel=0.0)
ln.parent = h["root"]
cam, tgt = camera((1.35, 0.8, 1.2), (0.95, 1.6, 1.16), lens=30, fstop=4.5)
key(cam, 0, loc=(1.35, 0.8, 1.19)); key(cam, DUR, loc=(0.1, 0.8, 1.25))
key(tgt, 0, loc=(0.95, 1.6, 1.16)); key(tgt, DUR, loc=(-0.3, 1.6, 1.18))
