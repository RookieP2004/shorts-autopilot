# 2026-12-18-a: "Could a wardrobe really be a portal?" (fiction-made-real; antique-dealer Ved sells an old wardrobe).
# Built from the November reference build jobs/2026-11-28-b (assets.py + build_job.py): dressed Blender sets with wide /
# medium / low / close plates + Blender cut-outs. Sets: Ved's antique shop (the wardrobe, grandfather clock, clock wall,
# gramophone, globe, armchair, rug, snowy window) and a snowy pine forest with the wardrobe standing in it.
# Plates: shop_wide, shop_wardrobe, shop_low, shop_clocks, forest_wide, forest_close. Cut-out: satellite.
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-18-a/shots/portalkit.py")).read())

ONLY = os.environ.get("BK_ONLY", "")
SAMP = 26


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


def want(n):
    return not ONLY or n in ONLY.split(",")


if any(want(n) for n in ("shop_wide", "shop_low", "shop_clocks")):
    reset(1080, 1920, 30, 0.1, samples=SAMP, bloom=0.25, exposure=0.1)
    shop(open_deg=0.0, glow=False)
    if want("shop_wide"):
        camera((0.3, -3.4, 1.5), (-0.2, 2.6, 1.3), lens=20, fstop=8.0)
        still("plate_shop_wide", 1080, 1920, SAMP)
    if want("shop_low"):
        drop_cams(); cam, _ = camera((1.2, -1.6, 0.42), (-0.6, 2.8, 2.1), lens=19, fstop=6.0)
        dutch(cam, 3)
        still("plate_shop_low", 1080, 1920, SAMP)
    if want("shop_clocks"):
        drop_cams(); camera((0.4, -0.4, 1.6), (3.45, 1.4, 1.85), lens=22, fstop=5.0)
        still("plate_shop_clocks", 1080, 1920, SAMP)

if want("shop_wardrobe"):
    reset(1080, 1920, 30, 0.1, samples=SAMP, bloom=0.3, exposure=0.1)
    shop(open_deg=38.0, glow=True)
    camera((-0.15, -0.6, 1.45), (-0.5, 2.6, 1.15), lens=24, fstop=4.5)
    still("plate_shop_wardrobe", 1080, 1920, SAMP)

if any(want(n) for n in ("forest_wide", "forest_close")):
    reset(1080, 1920, 30, 0.1, samples=SAMP, bloom=0.3, exposure=0.1)
    forest()
    if want("forest_wide"):
        camera((0.5, -4.8, 1.6), (0.0, 3.0, 1.5), lens=22, fstop=8.0)
        still("plate_forest_wide", 1080, 1920, SAMP)
    if want("forest_close"):
        drop_cams(); camera((-0.9, -1.4, 1.25), (0.1, 2.4, 1.3), lens=26, fstop=5.0)
        still("plate_forest_close", 1080, 1920, SAMP)

if want("cutouts"):
    reset(800, 800, samples=32, transparent=True, bloom=0.2)
    world_hdri("studio", 0.6, backdrop=None)
    area_light((-2, -3, 3), (0, 0, 0), 600, 3, "#fff0dc", "k")
    area_light((2.5, 2.5, 2), (0, 0, 0), 300, 2, "#d0e8ff", "r")
    satellite((0, 0, 0))
    sprite_camera((0, 0, 0), dist=4.6, height=1.0, lens=50, azimuth=-25)
    still("satellite", 800, 800, 32, transparent=True, crop=True)
