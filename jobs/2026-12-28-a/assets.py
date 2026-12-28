# 2026-12-28-a: "Walking through a door makes you forget" (big-question; inventor Ved runs the doorway test).
# Built from the November reference builds jobs/2026-11-29-a / 2026-11-30-a (dressed sets with wide / medium / low
# plates + Blender cut-outs). Sets: the house (the Christmas living room with a real doorway onto a bright kitchen) and
# inventor Ved's workshop (pegboard, workbench with blueprints, whiteboard, the test rig: a free-standing door between two
# tables with boxes). Plates: lr_wide, lr_door, kit_wide, kit_back, ws_wide, ws_rig, ws_low. Cut-outs: spoon, rigdoor.
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-28-a/shots/doorkit.py")).read())

ONLY = os.environ.get("BK_ONLY", "")
S = 24


def want(n):
    return not ONLY or n in ONLY.split(",")


if any(want(n) for n in ("lr_wide", "lr_door", "kit_wide", "kit_back")):
    reset(1080, 1920, 30, 0.1, samples=S, bloom=0.25, exposure=-0.3)
    home_set(door_angle=80)
    if want("lr_wide"):
        camera((0.7, -3.4, 1.6), (-0.4, 2.8, 1.25), lens=21, fstop=8.0)
        still("plate_lr_wide", 1080, 1920, S)
    if want("lr_door"):
        drop_cams(); camera((0.2, -0.4, 1.5), (-1.0, 3.6, 1.15), lens=24, fstop=5.0)
        still("plate_lr_door", 1080, 1920, S)
    if want("kit_wide"):
        drop_cams(); camera((-1.0, 3.4, 1.55), (-1.75, 6.6, 1.0), lens=18, fstop=6.0)
        still("plate_kit_wide", 1080, 1920, S)
    if want("kit_back"):
        drop_cams(); camera((-1.6, 6.0, 1.5), (-0.95, 2.0, 1.15), lens=20, fstop=6.0)
        still("plate_kit_back", 1080, 1920, S)

if any(want(n) for n in ("ws_wide", "ws_rig", "ws_low")):
    reset(1080, 1920, 30, 0.1, samples=S, bloom=0.25, exposure=-0.2)
    workshop(door_angle=70)
    if want("ws_wide"):
        camera((0.4, -3.0, 1.55), (0.2, 2.0, 1.35), lens=22, fstop=8.0)
        still("plate_ws_wide", 1080, 1920, S)
    if want("ws_rig"):
        drop_cams(); camera((-0.9, -1.6, 1.5), (0.4, 1.2, 1.1), lens=26, fstop=5.0)
        still("plate_ws_rig", 1080, 1920, S)
    if want("ws_low"):
        drop_cams(); cam, _ = camera((0.7, -1.9, 0.42), (0.1, 1.5, 1.9), lens=19, fstop=6.0)
        dutch(cam, 3)
        still("plate_ws_low", 1080, 1920, S)

if want("cutouts"):
    reset(800, 800, samples=32, transparent=True, bloom=0.3)
    world_hdri("studio", 0.6, backdrop=None)
    area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
    area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#d0e8ff", "r")
    st = M("spoon", "#d9dee4", metal=0.9, rough=0.18)
    box((0.06, 0.6, 0.02), (0, 0.12, 0), material=st, bevel=0.008)
    sphere(0.08, (0, -0.25, 0), scale=(1, 1.45, 0.3), material=st, seg=24)
    sprite_camera((0, -0.05, 0), dist=1.6, height=0.9, lens=50, azimuth=-30)
    still("spoon", 800, 800, 32, transparent=True, crop=True)
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "CURVE", "FONT", "EMPTY"):
            bpy.data.objects.remove(o)
    drop_cams()
    hang_door((0.47, 0, 0), 0.94, 2.12, 35, "cutdoor", "#2f6a8a")
    fr = M("rigframe", "#f6efe2", rough=0.4)
    box((0.1, 0.14, 2.2), (-0.52, 0, 1.1), material=fr, bevel=0.01)
    box((0.1, 0.14, 2.2), (0.52, 0, 1.1), material=fr, bevel=0.01)
    box((1.14, 0.14, 0.1), (0, 0, 2.2), material=fr, bevel=0.01)
    sprite_camera((0, 0, 1.1), dist=6.0, height=0.3, lens=50, azimuth=-22)
    still("door", 800, 800, 32, transparent=True, crop=True)
