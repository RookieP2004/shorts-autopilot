# Time-lapse: a crane along the river as willow thickets on both banks grow from bitten stubs to tall, golden bushes.
import os, math, random
exec(open(os.path.join(ROOT, "jobs/2026-11-29-b/shots/wolfkit.py")).read())
RIVER_OFF = 0.0
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.2, exposure=0.1)
ws = valley(seed=8, grass_area=(-8, 8, -9, 20), n_grass=34000, willows_at=[2, 5, 8, 11, 14, 17, 20, 24, 28, 33], aspens=True, wscale=0.15)
rnd = random.Random(2)
for i, w in enumerate(ws):
    t0 = 0.3 + (w.location.y / 34.0) * 1.2 + rnd.uniform(0, 0.3)
    key(w, 0, scale=(0.15, 0.15, 0.15), ease="LINEAR")
    key(w, t0, scale=(0.15, 0.15, 0.15), ease="LINEAR")
    key(w, min(DUR, t0 + 2.2), scale=(1.0, 1.0, 1.0 + rnd.uniform(0, 0.15)), ease="EASE_OUT")
cam, tgt = camera((0.0, -5.0, 0.8), (0.0, 10.0, 1.0), lens=26, fstop=8.0)
key(cam, 0, loc=(0.3, -5.5, 0.7)); key(cam, DUR, loc=(-0.3, -1.0, 3.6))
key(tgt, 0, loc=(0.0, 8.0, 1.0)); key(tgt, DUR, loc=(0.0, 16.0, 0.6))
