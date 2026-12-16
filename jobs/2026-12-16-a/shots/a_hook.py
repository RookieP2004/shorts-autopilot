# Hook: the camera dollies along the old grey galley while its planks are swapped, one by one, for new honey planks
# in a wave from stern to bow (the body replacing its cells, shown as the Ship of Theseus).
import os, math, random
exec(open(os.path.join(ROOT, "jobs/2026-12-16-a/shots/shipkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.2, exposure=0.05)
(A, objs), _ = harbour(ship_a=True, ship_b=False, new_frac=0.0)
for ob in bpy.data.objects:
    if ob.name.startswith("sign"):
        ob.hide_render = True                          # no half-cut SHIP TOURS words in the moving hook
rnd = random.Random(5)
L = 5.2
span = DUR - 0.9
for (side, i, k), o in objs.items():
    if side != -1:
        continue                                   # the far side is never seen
    yl = o.location[1]
    t = 0.15 + (yl + L) / (2 * L) * span + rnd.uniform(-0.12, 0.12) + (N_STRAKE - 1 - i) * 0.03
    n = plank(tuple(o.location), tuple(math.degrees(a) for a in o.rotation_euler), o.dimensions[1], new_wood(), o.name + "n")
    n.parent = A
    key(o, 0, scale=(1, 1, 1)); key(o, t, scale=(1, 1, 1)); key(o, t + 0.18, scale=(0.01, 0.01, 0.01))
    key(n, 0, scale=(0.01, 0.01, 0.01)); key(n, t + 0.1, scale=(0.01, 0.01, 0.01))
    key(n, t + 0.32, scale=(1.08, 1.08, 1.08)); key(n, t + 0.45, scale=(1, 1, 1))
cam, tgt = camera((0.4, -1.6, 0.95), (4.0, 1.5, 0.3), lens=24, fstop=5.6)
key(cam, 0, loc=(0.4, -2.4, 0.95)); key(cam, DUR, loc=(0.5, 2.4, 1.1))
key(tgt, 0, loc=(4.0, 0.8, 0.2)); key(tgt, DUR, loc=(4.0, 8.6, 0.7))
