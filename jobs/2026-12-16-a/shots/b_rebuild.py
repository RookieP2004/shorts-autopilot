# Hobbes's twist: the old grey planks fly in and rebuild a second galley on the left of the pier while the camera
# cranes up and back to show both ships side by side.
import os, math, random
exec(open(os.path.join(ROOT, "jobs/2026-12-16-a/shots/shipkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.2, exposure=0.05)
_, (B, objs) = harbour(ship_a=True, ship_b=True, new_frac=1.0, b_new=0.0)
rnd = random.Random(8)
span = DUR - 1.4
for (side, i, k), o in objs.items():
    fl = tuple(o.location); fr = tuple(math.degrees(a) for a in o.rotation_euler)
    t = 0.1 + i / N_STRAKE * span * 0.85 + rnd.uniform(0, span * 0.2)
    st = (fl[0] + rnd.uniform(-3, 3), fl[1] + rnd.uniform(-3, 3), fl[2] + rnd.uniform(3, 6))
    sr = (rnd.uniform(-90, 90), rnd.uniform(-60, 60), rnd.uniform(-90, 90))
    key(o, 0, loc=st, rot=sr, scale=(1, 1, 1))
    key(o, max(0.05, t - 0.5), loc=st, rot=sr, scale=(1, 1, 1))
    key(o, t, loc=fl, rot=fr, scale=(1, 1, 1))
for ob in list(bpy.data.objects):                  # mast, sail and fittings of ship B appear once the hull is built
    if ob.parent == B and not ob.name.startswith("plB"):
        s0 = tuple(ob.scale)
        key(ob, 0, scale=(0.001, 0.001, 0.001)); key(ob, DUR - 1.3, scale=(0.001, 0.001, 0.001))
        key(ob, DUR - 0.9, scale=s0)
cam, tgt = camera((-1.2, -1.0, 1.5), (-4.2, 4.0, 0.6), lens=22, fstop=8.0)
key(cam, 0, loc=(-1.0, -1.2, 1.4)); key(cam, DUR, loc=(0.0, -7.6, 2.6))
key(tgt, 0, loc=(-4.0, 4.0, 0.7)); key(tgt, DUR, loc=(0.0, 6.0, 1.7))
