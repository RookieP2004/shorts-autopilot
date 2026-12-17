# 2026-12-17-a: "Gift cards: the coffee nobody drank" (big-question told as a case; Store-manager Ved).
# Built from the November reference build jobs/2026-11-29-a (dressed sets with wide / medium / low plates + Blender
# cut-outs). Sets: the BEAN TOWN cafe at Christmas (counter, till, espresso machine, pastry case, gift-card rack, tree,
# string lights, snowy windows, cafe tables) and a home kitchen with an open junk drawer full of forgotten gift cards.
# Plates: cafe_wide, cafe_counter, cafe_low, kit_wide, kit_drawer. Cut-outs: gcard (a $50 card), cup.
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-17-a/shots/giftkit.py")).read())

ONLY = os.environ.get("BK_ONLY", "")


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


def want(n):
    return not ONLY or n in ONLY.split(",")


if any(want(n) for n in ("cafe_wide", "cafe_counter", "cafe_low")):
    reset(1080, 1920, 30, 0.1, samples=28, bloom=0.25, exposure=0.1)
    cafe()
    if want("cafe_wide"):
        camera((0.3, -3.6, 1.45), (0.3, 2.5, 1.3), lens=20, fstop=8.0)
        still("plate_cafe_wide", 1080, 1920, 28)
    if want("cafe_counter"):
        drop_cams(); camera((0.9, -0.45, 1.55), (0.85, 1.9, 1.15), lens=26, fstop=4.5)
        still("plate_cafe_counter", 1080, 1920, 28)
    if want("cafe_low"):
        drop_cams(); cam, _ = camera((1.3, -1.6, 0.42), (-0.4, 3.2, 2.1), lens=19, fstop=6.0)
        dutch(cam, 3)
        still("plate_cafe_low", 1080, 1920, 28)

if any(want(n) for n in ("kit_wide", "kit_drawer")):
    reset(1080, 1920, 30, 0.1, samples=28, bloom=0.25, exposure=0.1)
    kitchen()
    if want("kit_wide"):
        camera((0.3, -2.5, 1.45), (0.0, 1.8, 1.15), lens=20, fstop=8.0)
        still("plate_kit_wide", 1080, 1920, 28)
    if want("kit_drawer"):
        drop_cams(); camera((0.0, 0.2, 1.35), (0.0, 1.06, 0.62), lens=28, fstop=4.0)
        still("plate_kit_drawer", 1080, 1920, 28)

if want("cutouts"):
    reset(800, 800, samples=36, transparent=True, bloom=0.2)
    world_hdri("studio", 0.6, backdrop=None)
    area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
    area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#d0e8ff", "r")
    c = gift_card((0, 0, 0.3), rot=(62, 0, -12), w=0.6, i=0, name="hero_card")
    sprite_camera((0, 0, 0.3), dist=1.6, height=0.1, lens=50, azimuth=-6)
    still("gcard", 800, 800, 36, transparent=True, crop=True)
    bpy.data.objects.remove(c.children[0])
    bpy.data.objects.remove(c)
    drop_cams()
    cup((0, 0, 0), s=3.0)
    sprite_camera((0, 0, 0.22), dist=1.6, height=0.35, lens=50, azimuth=-15)
    still("cup", 800, 800, 36, transparent=True, crop=True)
