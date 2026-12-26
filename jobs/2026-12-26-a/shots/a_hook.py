# Hook: the camera pushes in on CORNER MART's gift-card wall; one sealed card slides out of its pack toward us and
# turns over: its back already reads BALANCE $0.00. Illustrative.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-26-a/shots/martkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=-0.75)
packs = mart()
for o in bpy.data.objects:
    if o.name.startswith(("giftsign", "sign")):
        o.hide_render = True                      # the hook headline sits up there: no sign words under it
b, c = [p for p in packs if p[0].name == "pk12"][0]
c.hide_render = True
HX, HY, HZ = b.location.x, b.location.y - 0.012, b.location.z - 0.02
hero = box((0.29, 0.183, 0.004), (HX, HY, HZ), (90, 0, 0), material=M("cardedge", "#f4f1ea", rough=0.4), bevel=0.001, name="hero")
f = plane(0.286, 0.18, (0, 0, 0.0021), material=card_mat(7), name="hero_f"); f.parent = hero
k = plane(0.286, 0.18, (0, 0, -0.0021), rot=(0, 180, 0), material=M("backface", "#ffffff", rough=0.5, image=back_tex(True)), name="hero_b"); k.parent = hero
key(hero, 0, loc=(HX, HY, HZ), rot=(90, 0, 0))
key(hero, 0.5, loc=(HX, HY, HZ), rot=(90, 0, 0))
key(hero, 1.2, loc=(HX + 0.05, HY - 0.7, HZ + 0.08), rot=(90, 0, 0))
key(hero, 2.0, loc=(HX + 0.06, HY - 0.85, HZ + 0.09), rot=(90, 0, 180))
key(hero, DUR, loc=(HX + 0.06, HY - 0.9, HZ + 0.09), rot=(90, 0, 186))
cam, tgt = camera((-0.3, -1.4, 1.5), (HX, HY, HZ), lens=30, fstop=3.2)
key(cam, 0, loc=(-0.25, -1.5, 1.52)); key(cam, 2.0, loc=(-0.75, 0.45, 1.4)); key(cam, DUR, loc=(-0.8, 0.62, 1.38))
key(tgt, 0, loc=(HX, HY, HZ)); key(tgt, 1.2, loc=(HX + 0.05, HY - 0.7, HZ + 0.08)); key(tgt, DUR, loc=(HX + 0.06, HY - 0.9, HZ + 0.09))
