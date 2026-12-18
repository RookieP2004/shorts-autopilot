# Hook: in Ved's antique shop the camera pushes in on the old wardrobe; its doors swing open on cold white light and
# snowflakes drift out toward us.
import os, math, random
exec(open(os.path.join(ROOT, "jobs/2026-12-18-a/shots/portalkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=0.1)
shop(open_deg=0.0, glow=True)
L = bpy.data.objects["wd_hinge-1"]
R = bpy.data.objects["wd_hinge1"]
for pv, sd in ((L, -1), (R, 1)):
    key(pv, 0, rot=(0, 0, 0)); key(pv, 0.35, rot=(0, 0, 0))
    key(pv, 1.5, rot=(0, 0, sd * 78)); key(pv, 1.75, rot=(0, 0, sd * 72))
rnd = random.Random(9)
fm = M("flake", "#ffffff", emit="#ffffff", emit_strength=2.0)
for k in range(46):
    x0, z0 = rnd.uniform(-1.0, 0.0), rnd.uniform(0.5, 2.1)
    t0 = 0.8 + rnd.uniform(0, 1.6)
    f = sphere(rnd.uniform(0.01, 0.022), (x0, 2.6, z0), material=fm, seg=8)
    key(f, 0, loc=(x0, 2.6, z0), scale=(0.001, 0.001, 0.001), ease="LINEAR")
    key(f, t0, loc=(x0, 2.6, z0), scale=(0.001, 0.001, 0.001), ease="LINEAR")
    key(f, t0 + 0.05, scale=(1, 1, 1), ease="LINEAR")
    key(f, DUR, loc=(x0 + rnd.uniform(-0.6, 0.6), 2.6 - (DUR - t0) * rnd.uniform(0.6, 1.1), z0 - rnd.uniform(0.1, 0.5)), ease="LINEAR")
cam, tgt = camera((-0.2, -1.6, 1.5), (-0.5, 2.6, 1.25), lens=24, fstop=4.5)
key(cam, 0, loc=(-0.15, -1.7, 1.5)); key(cam, DUR, loc=(-0.45, 0.4, 1.38))
key(tgt, 0, loc=(-0.5, 2.6, 1.25)); key(tgt, DUR, loc=(-0.5, 2.8, 1.25))
