# Hook: BLUE PLATE's back kitchen. The camera pushes in on the steel fridge; both doors swing open, cold blue light
# spills out over the leftovers, and the camera keeps gliding into the shelves. Illustrative.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-27-a/shots/dinerkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=-0.35)
hL, hR = diner()
for o in bpy.data.objects:
    if o.name.startswith("sign"):
        o.hide_render = True
for h, a in ((hL, -105), (hR, 105)):
    key(h, 0, rot=(0, 0, 0)); key(h, 0.35, rot=(0, 0, 0)); key(h, 1.4, rot=(0, 0, a)); key(h, DUR, rot=(0, 0, a * 1.02))
cam, tgt = camera((1.6, -1.2, 1.5), (2.2, 2.4, 1.2), lens=26, fstop=4.0)
key(cam, 0, loc=(1.55, -1.1, 1.52)); key(cam, 1.4, loc=(1.95, 0.4, 1.38)); key(cam, DUR, loc=(2.15, 1.2, 1.3))
key(tgt, 0, loc=(2.2, 2.2, 1.25)); key(tgt, DUR, loc=(2.0, 2.6, 1.1))
