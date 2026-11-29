# Hook: a pack of grey wolves trots out of the golden valley straight at a low camera, elk grazing by the river behind.
import os, math, random
exec(open(os.path.join(ROOT, "jobs/2026-11-29-b/shots/wolfkit.py")).read())
RIVER_OFF = 7.0
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.2, exposure=0.1)
valley(seed=3, grass_area=(-5, 6, -7, 16), n_grass=45000, willows_at=[30, 36, 44], aspens=True)
rnd = random.Random(4)
pack = [(-2.4, 5.6), (-3.4, 6.8), (-1.6, 7.3), (-2.8, 8.4), (-2.0, 9.6)]
for i, (x0, y0) in enumerate(pack):
    r, t, l = quad("wolf", 1.0, f"wolf{i}", seed=i + 1)
    sp = rnd.uniform(1.45, 1.6)
    hd = -62 + rnd.uniform(-4, 4)
    dx, dy = math.cos(math.radians(hd)), math.sin(math.radians(hd))
    key(r, 0, loc=(x0, y0, 0), rot=(0, 0, hd), ease="LINEAR")
    key(r, DUR, loc=(x0 + dx * sp * DUR, y0 + dy * sp * DUR, 0), rot=(0, 0, hd + rnd.uniform(-4, 4)), ease="LINEAR")
    gait(t, l, 0, DUR, period=rnd.uniform(0.46, 0.52), phase=rnd.random())
for i in range(9):
    y = rnd.uniform(26, 40)
    x = river_x(y) + rnd.choice([-1, 1]) * rnd.uniform(3, 7)
    r, t, l = quad("elk", 1.0, f"elk{i}", seed=i + 10, antlers=(i % 3 == 0))
    r.location = (x, y, 0)
    r.rotation_euler = (0, 0, math.radians(rnd.uniform(0, 360)))
    graze(t, 0, DUR, phase=rnd.random())
cam, tgt = camera((1.4, -2.4, 1.0), (-2.0, 8.0, 1.0), lens=32, fstop=5.6)
key(cam, 0, loc=(1.6, -2.2, 1.0)); key(cam, DUR, loc=(1.1, -3.6, 1.1))
key(tgt, 0, loc=(-2.6, 8.5, 1.1)); key(tgt, DUR, loc=(0.4, 3.5, 0.8))
