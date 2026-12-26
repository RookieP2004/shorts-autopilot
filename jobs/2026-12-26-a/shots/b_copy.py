# After hours at CORNER MART (night mood): the camera arcs past the gift-card wall under one hard spot while glowing
# number strips lift off six packs and drift away into the dark ("someone copied the number"). Stylised, no method shown.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-26-a/shots/martkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.45, exposure=-0.9, motion_blur=False)
packs = mart(night=True)
for o in bpy.data.objects:
    if o.name.startswith("giftsign"):
        o.hide_render = True
from PIL import Image as _I2, ImageDraw as _D2


def num_mat(n):
    p = os.path.join(_KDIR, f"tex_num{n}.png")
    if not os.path.exists(p):
        im = _I2.new("RGBA", (800, 200), (0, 0, 0, 0))
        d = _D2.Draw(im)
        d.rounded_rectangle([4, 4, 795, 195], radius=40, fill=(8, 22, 48, 210), outline=(95, 208, 255, 255), width=12)
        d.text((400, 100), f"#### {n}", font=_font("Anton-Regular.ttf", 130), fill=(190, 240, 255, 255), anchor="mm")
        im.save(p)
    return mat(f"num{n}", "#ffffff", emit="#5fd0ff", emit_strength=1.2, image=p)
pick = ["pk01", "pk03", "pk10", "pk12", "pk21", "pk24"]
for i, (b, c) in enumerate([p for p in packs if p[0].name in pick]):
    x, y, z = b.location
    t = plane(0.44, 0.11, (x, y - 0.03, z - 0.02), rot=(90, 0, 0), material=num_mat(4100 + 37 * i), name=f"num{i}")
    t0 = 0.15 + i * 0.2
    key(t, 0, loc=(x, y - 0.03, z - 0.02), scale=(0.01, 0.01, 0.01))
    key(t, t0, loc=(x, y - 0.03, z - 0.02), scale=(0.01, 0.01, 0.01))
    key(t, t0 + 0.3, loc=(x, y - 0.18, z + 0.02), scale=(1, 1, 1))
    key(t, t0 + 1.3, loc=(x - 0.12, y - 0.3, z + 0.08), scale=(1, 1, 1))
    key(t, t0 + 2.6, loc=(x - 1.1, y - 0.7, z + 0.3), scale=(0.5, 0.5, 0.5))
    key(t, t0 + 3.0, loc=(x - 1.4, y - 0.8, z + 0.35), scale=(0.01, 0.01, 0.01))
cam, tgt = camera((0.9, -1.2, 1.35), (-0.9, 2.2, 1.15), lens=26, fstop=3.0)
key(cam, 0, loc=(0.7, -0.7, 1.35)); key(cam, DUR, loc=(-0.3, 0.0, 1.28))
key(tgt, 0, loc=(-0.8, 2.2, 1.15)); key(tgt, DUR, loc=(-1.15, 1.9, 1.15))
