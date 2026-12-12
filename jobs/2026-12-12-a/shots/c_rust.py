# "Iron plus oxygen plus water makes rust": a macro on a few iron grains beside a water drop and salt; oxygen
# molecules land on them and each grain turns rust-orange with a pulse of heat while the camera orbits slowly.
import os, random
exec(open(os.path.join(ROOT, "jobs/2026-12-12-a/shots/warmkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.4, exposure=0.0)
packet_inside(n_iron=70, seed=8, area=(-1.2, 1.2, -0.2, 2.4), rust_wave=(0.6, DUR - 0.6), dur=DUR, wall=False)
water = M("water", "#cfe9ff")
sphere(0.16, (0.15, 0.55, 0.2), scale=(1, 1, 0.8), material=water, seg=28)
rnd = random.Random(4)
for i in range(16):
    t0 = 0.1 + i * (DUR - 1.2) / 16
    sx, sy, sz = rnd.uniform(-1.2, 1.2), rnd.uniform(-0.6, 0.2), rnd.uniform(1.0, 1.8)
    m = o2((sx, sy, sz), name=f"o2_{i}")
    g, r, loc = GRAINS[rnd.randrange(len(GRAINS))]
    key(m, 0, loc=(sx, sy, sz), scale=(0.001, 0.001, 0.001), ease="LINEAR")
    key(m, t0, loc=(sx, sy, sz), scale=(0.001, 0.001, 0.001), ease="LINEAR")
    key(m, t0 + 0.15, scale=(1, 1, 1))
    key(m, t0 + 0.9, loc=(loc[0], loc[1], loc[2] + r), rot=(rnd.uniform(90, 300), 0, rnd.uniform(0, 200)), ease="EASE_IN")
    key(m, t0 + 1.0, scale=(0.001, 0.001, 0.001))
cam, tgt = camera((0.8, -0.9, 0.7), (0.0, 0.8, 0.15), lens=30, fstop=3.5)
key(cam, 0, loc=(1.1, -1.2, 1.45)); key(cam, DUR, loc=(-0.9, -1.3, 1.15))
key(tgt, 0, loc=(0.1, 0.9, 0.15)); key(tgt, DUR, loc=(-0.1, 0.8, 0.12))
