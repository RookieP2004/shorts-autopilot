# Inside the eye (illustrative): summer's gold mirror. A ray of light comes in past the rods, hits the gold fibres and
# bounces straight back out the way it came.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-29-a/shots/herdkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.45, exposure=0.1)
fibres, rods = eye_inside("summer", spacing=0.34)
a = ray((0.8, -3.0, 4.2), (0.2, 3.7, 2.3), "#fff0b0", r=0.07, name="in")
b = ray((0.2, 3.7, 2.3), (-0.5, -3.0, 4.3), "#ffd060", r=0.07, name="out")
key(a, 0, scale=(1, 1, 0.001)); key(a, DUR * 0.4, scale=(1, 1, 1.0), ease="LINEAR")
key(b, 0, scale=(1, 1, 0.001)); key(b, DUR * 0.42, scale=(1, 1, 0.001)); key(b, DUR * 0.85, scale=(1, 1, 1.0), ease="LINEAR")
cam, tgt = camera((2.6, -2.6, 2.8), (0.2, 3.4, 2.4), lens=24, fstop=6.0)
key(cam, 0, loc=(2.6, -2.6, 2.8)); key(cam, DUR, loc=(1.6, -0.6, 2.6))
key(tgt, 0, loc=(0.2, 3.4, 2.4)); key(tgt, DUR, loc=(0.0, 3.6, 2.3))
