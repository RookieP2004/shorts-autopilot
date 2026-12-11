# Firsts: close on the packed AGE 7 shelf; three glowing new books (school, snow, pet) slide into the gaps one by one
# while the camera drifts and pushes in.
import os
exec(open(os.path.join(ROOT, "jobs/2026-12-11-a/shots/timekit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=0.0)
long_shelf()
cols = ["#ffd25a", "#5fb8ff", "#ff8a5c"]
xs = [-4.1, -3.75, -3.4]
zs = [1.46, 0.78, 1.46]
for k, (c, x, z) in enumerate(zip(cols, xs, zs)):
    b = box((0.12, 0.32, 0.5), (x, -1.2, z + 0.28), material=M("new" + c, c, emit=c, emit_strength=3.0, rough=0.4),
            bevel=0.01, name=f"newbook{k}")
    t0 = 0.25 + k * 0.7
    key(b, 0, loc=(x, -1.4, z + 0.28), rot=(0, 0, 25), scale=0.001)
    key(b, t0, loc=(x, -1.4, z + 0.28), rot=(0, 0, 25), scale=0.001)
    key(b, t0 + 0.15, loc=(x, -1.0, z + 0.32), rot=(0, 0, 18), scale=1.0)
    key(b, t0 + 0.55, loc=(x, 0.12, z + 0.28), rot=(0, 0, 0), scale=1.0)
cam, tgt = camera((-4.6, -2.3, 1.5), (-3.9, 0.5, 1.75), lens=28, fstop=4.0)
key(cam, 0, loc=(-4.6, -2.3, 1.5)); key(cam, DUR, loc=(-3.6, -1.9, 1.65))
key(tgt, 0, loc=(-3.9, 0.5, 1.75)); key(tgt, DUR, loc=(-3.7, 0.5, 1.7))
