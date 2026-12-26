# Checkout at CORNER MART: the camera glides along the counter to a card by the terminal; a gold "$50" rises off it as
# it is loaded, then streaks away toward the door, and a red "$0" lands on the card. Illustrative.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-26-a/shots/martkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=-0.45, motion_blur=False)
mart()
for o in bpy.data.objects:
    if o.name.startswith("sign"):
        o.hide_render = True
CX, CY, CZ = 1.55, 0.78, 1.052
card = gift_card((CX, CY, CZ), rot=(0, 0, 8), w=0.26, i=2, name="ccard")
gold = M("gold50", "#ffcf3a", metal=0.9, rough=0.2, emit="#ffb020", emit_strength=1.2)
red = M("red0", "#e2313b", rough=0.3, emit="#ff3040", emit_strength=2.5)
d = text3d("$50", size=0.24, loc=(CX, CY - 0.02, CZ + 0.12), material=gold, extrude=0.02, name="d50")
key(d, 0, scale=(0.01, 0.01, 0.01)); key(d, 0.5, scale=(0.01, 0.01, 0.01), loc=(CX, CY - 0.02, CZ + 0.05))
key(d, 0.85, scale=(1.1, 1.1, 1.1), loc=(CX, CY - 0.02, CZ + 0.2)); key(d, 1.0, scale=(1, 1, 1))
key(d, 1.5, loc=(CX, CY - 0.02, CZ + 0.2), scale=(1, 1, 1))
key(d, 2.0, loc=(CX - 2.8, CY - 2.6, CZ + 0.5), scale=(0.2, 0.2, 0.2))
key(d, 2.1, scale=(0.01, 0.01, 0.01))
z = text3d("$0", size=0.22, loc=(CX, CY - 0.02, CZ + 0.13), material=red, extrude=0.02, name="d0")
key(z, 0, scale=(0.01, 0.01, 0.01)); key(z, 2.05, scale=(0.01, 0.01, 0.01))
key(z, 2.3, scale=(1.15, 1.15, 1.15)); key(z, 2.45, scale=(1, 1, 1))
cam, tgt = camera((0.4, -0.6, 1.45), (CX, CY, CZ + 0.1), lens=30, fstop=9.0)
key(cam, 0, loc=(0.6, -0.55, 1.45)); key(cam, DUR, loc=(1.3, 0.05, 1.32))
key(tgt, 0, loc=(CX - 0.1, CY, CZ + 0.08)); key(tgt, DUR, loc=(CX, CY, CZ + 0.12))
