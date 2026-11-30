# "Your spleen squeezes": inside a bright body tunnel, the spleen pulses smaller and a stream of red blood cells
# pours out along the vessel while the camera glides past it.
import math, os, random
exec(open(os.path.join(ROOT, "jobs/2026-11-30-a/shots/poolkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=0.1)
body_tunnel()
sp = spleen((0, 3.0, -0.4))
s0 = tuple(sp.scale)
for k, t in enumerate((0.0, 0.7, 1.2, 1.9, 2.4, 3.1, DUR)):
    f = 1.0 if k % 2 == 0 else 0.86
    key(sp, t, scale=(s0[0] * f, s0[1] * f, s0[2] * f))
rnd = random.Random(7)
for i in range(46):
    t0 = 0.5 + i * (DUR - 1.2) / 46
    c = rbc((0.4, 3.0, -0.4), 0.21, name=f"rbc{i}")
    key(c, 0, scale=(0.001, 0.001, 0.001), ease="LINEAR")
    key(c, t0, loc=(0.6 + rnd.uniform(-0.3, 0.3), 2.6, -0.2 + rnd.uniform(-0.3, 0.3)), scale=(0.001, 0.001, 0.001),
        rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), 0))
    key(c, t0 + 0.3, scale=(1, 1, 1))
    key(c, t0 + 2.2, loc=(4.5 + rnd.uniform(-0.5, 0.5), 2.2 + rnd.uniform(-1.2, 1.2), 0.6 + rnd.uniform(-1.2, 1.4)),
        rot=(rnd.uniform(180, 540), rnd.uniform(180, 400), rnd.uniform(0, 90)), ease="EASE_OUT")
cam, tgt = camera((-1.4, -2.8, 0.9), (0.6, 3.0, -0.2), lens=26, fstop=4.0)
key(cam, 0, loc=(-1.8, -3.0, 1.0)); key(cam, DUR, loc=(0.9, -1.4, 0.6))
key(tgt, 0, loc=(0.2, 3.0, -0.3)); key(tgt, DUR, loc=(2.2, 2.8, 0.1))
