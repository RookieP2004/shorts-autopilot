# 2026-12-20-a: "Titanic could float with 4 rooms flooded. The iceberg opened 6." (big-question; shipbuilder Ved).
# Built from the November reference builds (jobs/2026-11-28-b, 2026-11-30-a: assets.py + build_job.py): dressed Blender
# sets with wide / medium / low / close plates + Blender cut-outs. Sets: the shipyard design hall (a long glass test tank
# with a cutaway four-funnel liner model, drafting table, poster, windows, lifebuoys, ship's wheel, hardhats, crates) and
# the shipyard canteen kitchen (counter, fridge, sink, ice cube tray, jug).
# Plates: hall_wide, hall_desk, hall_tank, hall_low, hall_cut, can_wide, can_close. Cut-outs: lifeboat, tray.
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-20-a/shots/shipkit.py")).read())

ONLY = os.environ.get("BK_ONLY", "")
SAMP = 26


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


def want(n):
    return not ONLY or n in ONLY.split(",")


if any(want(n) for n in ("hall_wide", "hall_desk", "hall_tank", "hall_low", "hall_cut")):
    reset(1080, 1920, 30, 0.1, samples=SAMP, bloom=0.25, exposure=-0.25)
    hall()
    if want("hall_wide"):
        camera((0.3, -3.3, 1.6), (0.0, 2.0, 1.25), lens=19, fstop=8.0)
        still("plate_hall_wide", 1080, 1920, SAMP)
    if want("hall_desk"):
        drop_cams(); camera((-0.9, -2.6, 1.5), (-2.6, 0.8, 1.05), lens=22, fstop=5.0)
        still("plate_hall_desk", 1080, 1920, SAMP)
    if want("hall_tank"):
        drop_cams(); camera((-0.9, -1.2, 1.5), (0.5, 1.6, 1.15), lens=22, fstop=5.0)
        still("plate_hall_tank", 1080, 1920, SAMP)
    if want("hall_low"):
        drop_cams(); cam, _ = camera((1.3, -2.0, 0.42), (-0.4, 2.2, 1.9), lens=19, fstop=6.0)
        dutch(cam, 3)
        still("plate_hall_low", 1080, 1920, SAMP)
    if want("hall_cut"):
        drop_cams(); camera((0.55, 0.45, 1.24), (0.75, 1.7, 1.1), lens=30, fstop=4.0)
        still("plate_hall_cut", 1080, 1920, SAMP)

if any(want(n) for n in ("can_wide", "can_close")):
    reset(1080, 1920, 30, 0.1, samples=SAMP, bloom=0.25, exposure=-0.2)
    canteen()
    if want("can_wide"):
        camera((0.3, -3.6, 1.6), (0.0, 1.8, 1.1), lens=20, fstop=8.0)
        still("plate_can_wide", 1080, 1920, SAMP)
    if want("can_close"):
        drop_cams(); camera((-0.05, 1.0, 1.2), (-0.1, 1.62, 0.93), lens=40, fstop=4.0)
        still("plate_can_close", 1080, 1920, SAMP)

if want("cutouts"):
    reset(800, 800, samples=32, transparent=True, bloom=0.2)
    world_hdri("studio", 0.6, backdrop=None)
    area_light((-2, -3, 3), (0, 0, 0), 600, 3, "#fff0dc", "k")
    area_light((2.5, 2.5, 2), (0, 0, 0), 300, 2, "#d0e8ff", "r")
    # a white wooden lifeboat: a half ellipsoid hull (top cut off by a boolean), wooden gunwale and thwarts, red band
    wb = M("boat", "#f6f2e8", rough=0.4, coat=0.4)
    hb = sphere(1.0, (0, 0, 0.3), scale=(0.66, 0.24, 0.3), material=wb, seg=48, name="lb")
    cutter = box((3, 3, 1), (0, 0, 0.8), material=wb, bevel=0.0, name="cutter")
    md = hb.modifiers.new("cut", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = cutter
    cutter.hide_render = True
    torus(1.0, 0.02, (0, 0, 0.3), material=M("boatrim", "#a8743f", rough=0.5)).scale = (0.66, 0.24, 1.0)
    for bx in (-0.3, 0.0, 0.3):
        box((0.07, 0.42 * (1 - (bx / 0.66) ** 2) ** 0.5, 0.03), (bx, 0, 0.27), material=M("boatrim", "#a8743f", rough=0.5), bevel=0.005)
    band = sphere(1.0, (0, 0, 0.3), scale=(0.665, 0.245, 0.3), material=M("boatband", "#e0402e", rough=0.5), seg=48)
    c2 = box((3, 3, 1), (0, 0, 0.73), material=wb, bevel=0.0); c3 = box((3, 3, 1), (0, 0, -0.33), material=wb, bevel=0.0)
    for c in (c2, c3):
        mm = band.modifiers.new("c", "BOOLEAN"); mm.operation = "DIFFERENCE"; mm.object = c; c.hide_render = True
    sprite_camera((0, 0, 0.15), dist=3.0, height=1.3, lens=50, azimuth=-25)
    still("lifeboat", 800, 800, 32, transparent=True, crop=True)
    reset(800, 800, samples=32, transparent=True, bloom=0.2)
    world_hdri("studio", 0.6, backdrop=None)
    area_light((-2, -3, 3), (0, 0, 0), 600, 3, "#fff0dc", "k")
    area_light((2.5, 2.5, 2), (0, 0, 0), 300, 2, "#d0e8ff", "r")
    t = ice_tray((0, 0, 0), cell=0.1)
    for i in range(14):
        o = t["water"][i]
        if i < 5:
            o.scale = (1, 1, t["cellh"] * 0.9)
            o.location.z = t["cellh"] * 0.45 + 0.004
    sprite_camera((0, 0, 0.03), dist=1.7, height=1.0, lens=50, azimuth=-20)
    still("tray", 800, 800, 32, transparent=True, crop=True)
