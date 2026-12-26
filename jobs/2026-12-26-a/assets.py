# 2026-12-26-a: "Your gift card can be emptied before you open it" (myth-bust; project-lead Ved runs the stand-up).
# Built from the November reference builds jobs/2026-11-29-a / 2026-11-30-a (dressed sets with wide / medium / low
# plates + Blender cut-outs). Set: CORNER MART the day after Christmas (gift-card wall, checkout, aisles, cooler, tree),
# by day and after hours (night mood: one hard spot on the card wall, blue rim).
# Plates: mart_wide, mart_rack, mart_till, mart_low, night_wide, night_rack. Cut-outs: pack (a carded gift card),
# back0 (the card's back showing $0.00).
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-26-a/shots/martkit.py")).read())

ONLY = os.environ.get("BK_ONLY", "")
S = 24


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


def want(n):
    return not ONLY or n in ONLY.split(",")


if any(want(n) for n in ("mart_wide", "mart_rack", "mart_till", "mart_low")):
    reset(1080, 1920, 30, 0.1, samples=S, bloom=0.25, exposure=-0.45)
    mart()
    if want("mart_wide"):
        camera((0.3, -4.6, 1.55), (0.0, 2.5, 1.45), lens=22, fstop=8.0)
        still("plate_mart_wide", 1080, 1920, S)
    if want("mart_rack"):
        drop_cams(); camera((-0.2, -0.9, 1.45), (-0.95, 2.2, 1.2), lens=24, fstop=5.0)
        still("plate_mart_rack", 1080, 1920, S)
    def hide_sign(v=True):
        for o in bpy.data.objects:
            if o.name.startswith("sign"):
                o.hide_render = v
    if want("mart_till"):
        hide_sign()
        drop_cams(); camera((0.7, -1.3, 1.5), (1.75, 1.0, 1.0), lens=24, fstop=5.0)
        still("plate_mart_till", 1080, 1920, S)
    if want("mart_low"):
        drop_cams(); cam, _ = camera((0.9, -2.2, 0.42), (-0.6, 2.5, 2.0), lens=19, fstop=6.0)
        dutch(cam, 3)
        still("plate_mart_low", 1080, 1920, S)

if any(want(n) for n in ("night_wide", "night_rack")):
    reset(1080, 1920, 30, 0.1, samples=S, bloom=0.35, exposure=-0.9)
    mart(night=True)
    for o in bpy.data.objects:
        if o.name.startswith("sign"):
            o.hide_render = True
    if want("night_wide"):
        cam, _ = camera((0.6, -3.8, 1.6), (-0.6, 2.4, 1.2), lens=22, fstop=5.0)
        dutch(cam, -3)
        still("plate_night_wide", 1080, 1920, S)
    if want("night_rack"):
        drop_cams(); camera((0.1, -0.5, 1.3), (-0.9, 2.2, 1.2), lens=26, fstop=3.5)
        still("plate_night_rack", 1080, 1920, S)

if want("cutouts"):
    reset(800, 800, samples=32, transparent=True, bloom=0.2)
    world_hdri("studio", 0.6, backdrop=None)
    area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
    area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#d0e8ff", "r")
    b, c = pack((0, 0, 0.3), 0, w=0.5, name="hero")
    b.rotation_euler = (math.radians(90), 0, math.radians(-10))
    sprite_camera((0, 0, 0.3), dist=1.8, height=0.0, lens=50, azimuth=-4)
    still("pack", 800, 800, 32, transparent=True, crop=True)
    for o in list(bpy.data.objects):
        if o.type == "MESH":
            bpy.data.objects.remove(o)
    drop_cams()
    g = box((0.6, 0.378, 0.008), (0, 0, 0.3), (78, 0, 8), material=M("cedge", "#f4f1ea", rough=0.4), bevel=0.003, name="bk")
    f = plane(0.59, 0.37, (0, 0, 0.0045), material=M("backface", "#ffffff", rough=0.5, image=back_tex(True)), name="bkf")
    f.parent = g
    sprite_camera((0, 0, 0.3), dist=1.5, height=0.15, lens=50, azimuth=-6)
    still("back0", 800, 800, 32, transparent=True, crop=True)
