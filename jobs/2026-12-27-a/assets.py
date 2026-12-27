# 2026-12-27-a: "Your fridge doesn't make cold. It's a heater." (big-question; debate settled by diner-cook Ved).
# Built from the November reference builds jobs/2026-11-29-a / 2026-11-30-a (dressed sets with wide / medium / low
# plates + Blender cut-outs). Sets: the BLUE PLATE diner's back kitchen (grill line, two-door steel fridge with
# leftovers, wall thermometer, ticket rail, tree) and the cutaway stage (a giant cut-open fridge showing its loop).
# Plates: kit_wide, kit_fridge, kit_open, kit_low, kit_prep, cut_wide, cut_back. Cut-outs: therm, minifridge.
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-27-a/shots/dinerkit.py")).read())

ONLY = os.environ.get("BK_ONLY", "")
S = 24


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


def want(n):
    return not ONLY or n in ONLY.split(",")


def hide(prefix, v=True):
    for o in bpy.data.objects:
        if o.name.startswith(prefix):
            o.hide_render = v


if any(want(n) for n in ("kit_wide", "kit_fridge", "kit_low", "kit_prep")):
    reset(1080, 1920, 30, 0.1, samples=S, bloom=0.25, exposure=-0.35)
    diner()
    hide("sign")                                    # lesson 12-27: Ved's head sat on the sign's words in the wide
    if want("kit_wide"):
        camera((0.2, -3.9, 1.6), (0.3, 2.6, 1.3), lens=21, fstop=8.0)
        still("plate_kit_wide", 1080, 1920, S)
    if want("kit_fridge"):
        drop_cams(); camera((0.6, -1.6, 1.5), (2.2, 2.2, 1.15), lens=24, fstop=5.0)
        still("plate_kit_fridge", 1080, 1920, S)
    if want("kit_low"):
        drop_cams(); cam, _ = camera((-0.4, -2.4, 0.42), (1.4, 2.4, 1.9), lens=19, fstop=6.0)
        dutch(cam, 3)
        still("plate_kit_low", 1080, 1920, S)
    if want("kit_prep"):
        drop_cams(); camera((0.4, -1.4, 1.55), (-2.4, 1.2, 1.3), lens=24, fstop=5.0)
        still("plate_kit_prep", 1080, 1920, S)

if want("kit_open"):
    reset(1080, 1920, 30, 0.1, samples=S, bloom=0.3, exposure=-0.35)
    diner(open_l=100, open_r=-100)
    hide("sign")
    camera((1.1, -1.2, 1.45), (2.2, 2.4, 1.1), lens=24, fstop=5.0)
    still("plate_kit_open", 1080, 1920, S)

if any(want(n) for n in ("cut_wide", "cut_back")):
    reset(1080, 1920, 30, 0.1, samples=S, bloom=0.4, exposure=-0.2)
    cutaway()
    if want("cut_wide"):
        camera((2.6, -4.6, 1.9), (0.0, 0.3, 1.3), lens=24, fstop=8.0)
        still("plate_cut_wide", 1080, 1920, S)
    if want("cut_back"):
        drop_cams(); camera((2.6, 2.6, 1.0), (0.0, 0.8, 1.1), lens=26, fstop=5.0)
        still("plate_cut_back", 1080, 1920, S)

if want("cutouts"):
    reset(800, 800, samples=32, transparent=True, bloom=0.3)
    world_hdri("studio", 0.6, backdrop=None)
    area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
    area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#d0e8ff", "r")
    box((0.4, 0.06, 1.0), (0, 0, 0.5), material=M("thbody", "#f4f1ea", rough=0.4), bevel=0.04, name="thb")
    plane(0.36, 0.9, (0, -0.032, 0.5), rot=(90, 0, 0), material=M("therm", "#ffffff", rough=0.4, image=therm_tex(True)), name="thf")
    sprite_camera((0, 0, 0.5), dist=3.2, height=0.0, lens=50, azimuth=-8)
    still("therm", 800, 800, 32, transparent=True, crop=True)
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "CURVE", "FONT"):
            bpy.data.objects.remove(o)
    drop_cams()
    # a small fridge with its back coils glowing hot (thumbnail + payoff prop)
    fridge(0, 0, open_l=0, open_r=-35, name="mf")
    hot = M("hotcoil", "#ff8a3a", metal=0.5, rough=0.25, emit="#ff5a1a", emit_strength=3.0)
    pts = []
    for k in range(8):
        z = 0.3 + k * 0.22
        xs = (0.72, 0.72)
        pts += [(xs[0], 0.25 if k % 2 == 0 else -0.25, z), (xs[0], -0.25 if k % 2 == 0 else 0.25, z)]
    tube(pts, 0.03, hot, "mcoil")
    sprite_camera((0, 0, 1.0), dist=5.6, height=0.6, lens=50, azimuth=-30)
    still("minifridge", 800, 800, 32, transparent=True, crop=True)
