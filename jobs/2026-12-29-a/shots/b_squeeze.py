# Inside the eye (illustrative): the camera glides between rod cells toward the tapetum mirror; the collagen fibres
# squeeze together and the mirror turns from gold to deep blue.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-29-a/shots/herdkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.4, exposure=0.1)
fibres, rods = eye_inside("summer", spacing=0.34)
m = fibres[0][0].active_material
p = m.node_tree.nodes.get("Principled BSDF")
for t, col in ((0.0, (0.79, 0.43, 0.03)), (DUR * 0.25, (0.79, 0.43, 0.03)), (DUR * 0.85, (0.03, 0.15, 1.0)), (DUR, (0.03, 0.15, 1.0))):
    f = int(round(t * FPS)) + 1
    for nm in ("Base Color", "Emission Color"):
        p.inputs[nm].default_value = (*col, 1)
        p.inputs[nm].keyframe_insert("default_value", frame=f)
for f, r, k in fibres:
    y0, z0 = f.location.y, f.location.z
    y1 = 3.8 + r * 0.2 * 0.9
    z1 = -0.2 + k * 0.2 + (0.1 if r % 2 else 0) + 0.9
    key(f, 0, loc=(0, y0, z0)); key(f, DUR * 0.25, loc=(0, y0, z0)); key(f, DUR * 0.9, loc=(0, y1, z1)); key(f, DUR, loc=(0, y1, z1))
cam, tgt = camera((-1.2, -3.0, 2.6), (0.2, 4.2, 2.1), lens=24, fstop=6.0)
key(cam, 0, loc=(-1.2, -3.0, 2.6)); key(cam, DUR, loc=(0.1, 0.0, 2.2))
key(tgt, 0, loc=(0.2, 4.2, 2.1)); key(tgt, DUR, loc=(0.4, 4.4, 2.0))
