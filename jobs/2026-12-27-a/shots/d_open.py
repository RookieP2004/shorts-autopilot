# Door open: the camera pulls back from the open fridge in BLUE PLATE's kitchen; cold mist spills out at the bottom
# while orange heat rolls up from behind the fridge and spreads across the ceiling into the kitchen. Illustrative.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-27-a/shots/dinerkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.4, exposure=-0.35, motion_blur=False)
hL, hR = diner(open_l=100, open_r=-100)
for o in bpy.data.objects:
    if o.name.startswith("sign"):
        o.hide_render = True
th = [o for o in bpy.data.objects if o.name == "th2col"][0]
key(th, 0, scale=(1, 1, 0.45)); key(th, 0.6, scale=(1, 1, 0.45)); key(th, DUR, scale=(1, 1, 1.0))
area_light((2.2, 3.25, 2.3), (2.2, 2.0, 2.9), 220, 1.5, "#ff6a20", "backheat")
glow = [o for o in bpy.data.objects if o.name == "backheat"][0]
cam, tgt = camera((1.0, -0.6, 1.5), (1.7, 2.6, 1.5), lens=24, fstop=8.0)
key(cam, 0, loc=(1.1, -0.4, 1.5)); key(cam, DUR, loc=(0.4, -2.0, 1.7))
key(tgt, 0, loc=(1.6, 2.8, 1.55)); key(tgt, DUR, loc=(1.6, 2.4, 1.6))
