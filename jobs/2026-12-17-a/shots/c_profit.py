# Breakage becomes profit: three unspent gift cards lie on the counter, flip over one by one and land as gold coins on a
# growing stack, while the camera cranes over them. Illustrative.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-17-a/shots/giftkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=0.1)
cafe(cups_on_counter=False)
for o in list(bpy.data.objects):                        # no garland lumps in this close shot
    if o.active_material and o.active_material.name.startswith("garl"):
        bpy.data.objects.remove(o)
Z = 1.045
gold = M("gold", "#e0a32a", metal=1.0, rough=0.22)
SX, SY = 1.3, 1.66
for k in range(4):                                       # the stack that is already there
    cylinder(0.055, 0.016, (SX, SY, Z + 0.009 + 0.017 * k), material=gold, verts=40, bevel=0.003)
for k in range(3):
    x = 1.08 + k * 0.21
    y = 1.4
    rz = (k - 1) * 6
    g = gift_card((x, y, Z + 0.006), rot=(0, 0, rz), w=0.19, i=k, name=f"pc{k}")
    t = 0.35 + k * 0.45
    key(g, 0, rot=(0, 0, rz), loc=(x, y, Z + 0.006), scale=(1, 1, 1)); key(g, t, rot=(0, 0, rz), loc=(x, y, Z + 0.006), scale=(1, 1, 1))
    key(g, t + 0.2, rot=(0, 90, rz), loc=(x, y, Z + 0.14), scale=(1, 1, 1))
    key(g, t + 0.21, scale=(0.001, 0.001, 0.001))
    c = cylinder(0.055, 0.016, (x, y, Z + 0.14), rot=(0, 90, 0), material=gold, verts=40, bevel=0.003, name=f"coin{k}")
    key(c, 0, scale=(0.001, 0.001, 0.001)); key(c, t + 0.2, scale=(0.001, 0.001, 0.001))
    key(c, t + 0.22, scale=(1, 1, 1), rot=(0, 90, 0), loc=(x, y, Z + 0.14))
    key(c, t + 0.55, rot=(0, 360, 0), loc=((x + SX) / 2, (y + SY) / 2, Z + 0.32))
    key(c, t + 0.75, rot=(0, 360, 0), loc=(SX, SY, Z + 0.009 + 0.017 * (k + 4)))
cam, tgt = camera((1.15, 0.6, 1.55), (1.28, 1.55, 1.06), lens=24, fstop=4.0)
key(cam, 0, loc=(1.0, 0.6, 1.58)); key(cam, DUR, loc=(1.45, 0.78, 1.45))
key(tgt, 0, loc=(1.24, 1.55, 1.06)); key(tgt, DUR, loc=(1.3, 1.58, 1.08))
