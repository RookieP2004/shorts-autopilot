# Hook: close on the phone on the nightstand at night; app cards stand up over it and get swiped away one by one,
# while a floating battery's fill drops from green to red (illustrative: shows the claim, not a measurement).
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-13-a/shots/courtkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.1)
bedroom()
kinds = ["chat", "map", "music", "play", "cam"]
for i, kd in enumerate(kinds):
    x = 0.06 + i * 0.1
    col = dict(APPS)[kd]
    card = box((0.085, 0.007, 0.15), (x, 2.42, 0.8), rot=(0, 0, 31),
               material=M("card_" + kd, "#f4efe2", rough=0.4, coat=0.5), bevel=0.008, name="card%d" % i)
    ic = plane(0.068, 0.068, (0, -0.0045, 0.016), rot=(90, 0, 0),
               material=mat("cic_" + kd, "#ffffff", rough=0.3, image=icon_tex(kd, col)))
    ic.parent = card
    t0 = 0.35 + i * 0.5
    key(card, 0, loc=(x, 2.42, 0.8), rot=(0, 0, 31), scale=(1, 1, 1), ease="LINEAR")
    key(card, t0, loc=(x, 2.42, 0.8), rot=(0, 0, 31), scale=(1, 1, 1))
    key(card, t0 + 0.45, loc=(x + 0.03, 2.5, 1.25), rot=(-25, 10, 31 + 25), scale=(0.4, 0.4, 0.4), ease="EASE_IN")
    key(card, t0 + 0.5, loc=(x + 0.03, 2.5, 1.3), scale=(0.001, 0.001, 0.001), ease="LINEAR")
# floating battery: white shell, green fill shrinking in steps, red when low
bx, by, bz = 0.02, 2.42, 1.06
box((0.16, 0.012, 0.075), (bx, by, bz), rot=(0, 0, 31), material=M("bshell", "#2b3247", rough=0.3, emit="#ffffff", emit_strength=0.0), bevel=0.01)
box((0.012, 0.012, 0.03), (bx + 0.088 * math.cos(math.radians(31)), by + 0.088 * math.sin(math.radians(31)), bz), rot=(0, 0, 31),
    material=M("bshell", "#ffffff"), bevel=0.003)
fill_g = box((0.14, 0.016, 0.058), (bx, by - 0.008, bz), rot=(0, 0, 31),
             material=M("bfill", "#5ad690", emit="#5ad690", emit_strength=3), bevel=0.004, name="fill")
fill_r = box((0.14, 0.017, 0.058), (bx, by - 0.009, bz), rot=(0, 0, 31),
             material=M("bfillr", "#ff4a4a", emit="#ff4a4a", emit_strength=4), bevel=0.004, name="fillr")
c, s = math.cos(math.radians(31)), math.sin(math.radians(31))
def setfill(o, t, f):
    off = -0.07 * (1 - f)
    key(o, t, loc=(bx + off * c, by - 0.008 + off * s, bz), scale=(max(f, 0.001), 1, 1))
lv = [1.0, 0.82, 0.66, 0.5, 0.36, 0.22]
for i, f in enumerate(lv):
    t = 0.0 if i == 0 else 0.35 + (i - 1) * 0.5 + 0.35
    setfill(fill_g, t, f if f > 0.3 else 0.001)
    setfill(fill_r, t, 0.001 if f > 0.3 else f)
cam, tgt = camera((0.6, 1.9, 1.0), (0.15, 2.45, 0.82), lens=30, fstop=2.8)
key(cam, 0, loc=(0.62, 1.82, 1.02)); key(cam, DUR, loc=(0.45, 2.02, 0.95))
key(tgt, 0, loc=(0.14, 2.45, 0.82)); key(tgt, DUR, loc=(0.12, 2.45, 0.86))
