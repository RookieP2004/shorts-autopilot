# The Casimir effect (illustration): two polished metal plates under a glass bell jar, in a vacuum, creep together while
# the camera pushes in; glowing arrows push from outside.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-18-a/shots/portalkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=0.1)
pl, pr = lab()
key(pl, 0, loc=(-0.12, 0.4, 1.3)); key(pl, 0.7, loc=(-0.12, 0.4, 1.3)); key(pl, 3.0, loc=(-0.03, 0.4, 1.3))
key(pr, 0, loc=(0.12, 0.4, 1.3)); key(pr, 0.7, loc=(0.12, 0.4, 1.3)); key(pr, 3.0, loc=(0.03, 0.4, 1.3))
am = M("arrow", "#ffcf3a", emit="#ffcf3a", emit_strength=6)
for sd in (-1, 1):
    for dz in (-0.08, 0.08):
        a = cone(0.035, 0.09, (sd * 0.3, 0.4, 1.3 + dz), (0, sd * -90, 0), material=am)
        sh = cylinder(0.012, 0.09, (sd * 0.37, 0.4, 1.3 + dz), (0, 90, 0), material=am, bevel=0)
        for o in (a, sh):
            o.visible_shadow = False
            key(o, 0, scale=(0.001, 0.001, 0.001)); key(o, 0.9, scale=(0.001, 0.001, 0.001)); key(o, 1.2, scale=(1, 1, 1))
        key(a, 1.2, loc=(sd * 0.3, 0.4, 1.3 + dz)); key(a, 3.0, loc=(sd * 0.21, 0.4, 1.3 + dz))
        key(sh, 1.2, loc=(sd * 0.37, 0.4, 1.3 + dz)); key(sh, 3.0, loc=(sd * 0.28, 0.4, 1.3 + dz))
cam, tgt = camera((0.9, -1.4, 1.6), (0, 0.4, 1.3), lens=30, fstop=3.5)
key(cam, 0, loc=(0.9, -1.5, 1.65)); key(cam, DUR, loc=(0.3, -0.55, 1.42))
key(tgt, 0, loc=(0, 0.4, 1.28)); key(tgt, DUR, loc=(0, 0.4, 1.3))
