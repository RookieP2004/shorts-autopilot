# Elk on the run: a side-tracking shot as a herd of elk bolts across the shallow river, two wolves loping behind.
import os, math, random
exec(open(os.path.join(ROOT, "jobs/2026-11-29-b/shots/wolfkit.py")).read())
RIVER_OFF = 0.0
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.2, exposure=0.1)
valley(seed=5, grass_area=(-9, 9, -4, 12), n_grass=30000, willows_at=[16, 22], aspens=True)
rnd = random.Random(7)
for i in range(10):
    x0 = -7.5 + rnd.uniform(-2.5, 2.5)
    y0 = 5.0 + rnd.uniform(-1.8, 2.2)
    r, t, l = quad("elk", 1.0, f"elk{i}", seed=i + 10, antlers=(i % 4 == 0))
    sp = rnd.uniform(4.2, 5.0)
    key(r, 0, loc=(x0, y0, 0), rot=(0, 0, rnd.uniform(-6, 6)), ease="LINEAR")
    key(r, DUR, loc=(x0 + sp * DUR, y0 + rnd.uniform(-0.6, 0.6), 0), rot=(0, 0, rnd.uniform(-6, 6)), ease="LINEAR")
    gait(t, l, 0, DUR, period=rnd.uniform(0.5, 0.56), swing=34, bob=0.08, phase=rnd.random())
for i, (x0, y0) in enumerate([(-15.0, 6.5), (-16.5, 4.6)]):
    r, t, l = quad("wolf", 1.0, f"wolf{i}", seed=i + 2)
    key(r, 0, loc=(x0, y0, 0), rot=(0, 0, 0), ease="LINEAR")
    key(r, DUR, loc=(x0 + 5.0 * DUR, y0, 0), rot=(0, 0, 0), ease="LINEAR")
    gait(t, l, 0, DUR, period=0.4, swing=40, bob=0.06, phase=0.3 * i)
cam, tgt = camera((-6.0, -4.6, 1.6), (-5.0, 5.0, 1.0), lens=30, fstop=5.6)
key(cam, 0, loc=(-6.0, -4.6, 1.5)); key(cam, DUR, loc=(3.0, -4.9, 1.7))
key(tgt, 0, loc=(-5.5, 5.0, 1.6)); key(tgt, DUR, loc=(5.5, 5.0, 1.6))
