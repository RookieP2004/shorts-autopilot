# Hook: the camera pushes in over the BEAN TOWN counter; a row of paid-for coffees stands there, then each cup vanishes
# and a gift card pops up in its place (coffee that was paid for and never drunk). Illustrative.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-17-a/shots/giftkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=0.1)
cafe(cups_on_counter=False)
for ob in bpy.data.objects:
    if ob.name.startswith(("sign", "menu")):
        ob.hide_render = True                          # the hook headline sits on this wall: no sign words under it
Y, Z = 1.36, 1.045
for k in range(5):
    x = 0.3 + k * 0.22
    c = cup((x, Y, Z), s=1.1, sleeve=["#c98a4e", "#e2313b", "#2f7a46", "#c98a4e", "#e2313b"][k])
    t = 0.45 + k * 0.22
    key(c, 0, scale=(1, 1, 1)); key(c, t, scale=(1, 1, 1)); key(c, t + 0.16, scale=(0.01, 0.01, 0.01))
    g = gift_card((x, Y, Z + 0.075), rot=(72, 0, (k - 2) * 4), w=0.2, i=k, name=f"hk{k}")
    key(g, 0, scale=(0.01, 0.01, 0.01)); key(g, t + 0.08, scale=(0.01, 0.01, 0.01))
    key(g, t + 0.3, scale=(1.12, 1.12, 1.12)); key(g, t + 0.42, scale=(1, 1, 1))
cam, tgt = camera((0.74, 0.2, 1.38), (0.74, 1.4, 1.1), lens=24, fstop=4.0)
key(cam, 0, loc=(0.6, 0.15, 1.4)); key(cam, DUR, loc=(0.82, 0.55, 1.27))
key(tgt, 0, loc=(0.7, 1.4, 1.12)); key(tgt, DUR, loc=(0.76, 1.38, 1.12))
