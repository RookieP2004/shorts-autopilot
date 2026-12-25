# 2026-12-25-a: "You're doing half a million mph on your sofa. Why can't you feel it?" (big-question; fellow-friend Ved).
# Built from the November reference builds (jobs/2026-11-28-b, 2026-11-30-a: assets.py + build_job.py) and the November
# living room (jobs/2026-11-13-b / 11-18-b helpers): dressed Blender sets with wide / medium / low / close plates + cut-outs.
# Sets: a Christmas living room (red sofa under a snowy window, tree with presents, fireplace with stockings, bookshelf,
# coffee table with a brass orrery, cocoa, cookies) and an airliner cabin at cruise (seats, windows, bins, a tray table
# with a still glass of cola). Plates: lr_wide, lr_sofa, lr_low, lr_table, cab_wide, cab_tray. Cut-outs: orrery, cola.
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-25-a/shots/sofakit.py")).read())

ONLY = os.environ.get("BK_ONLY", "")
SAMP = 26


def want(n):
    return not ONLY or n in ONLY.split(",")


if any(want(n) for n in ("lr_wide", "lr_sofa", "lr_low", "lr_table")):
    reset(1080, 1920, 30, 0.1, samples=SAMP, bloom=0.25, exposure=-0.4)
    living_room()
    if want("lr_wide"):
        camera((1.5, -4.0, 1.6), (-0.1, 2.2, 1.05), lens=21, fstop=8.0)
        still("plate_lr_wide", 1080, 1920, SAMP)
    if want("lr_sofa"):
        drop_cams(); camera((0.8, -1.6, 1.35), (0.9, 2.6, 1.05), lens=24, fstop=5.0)
        still("plate_lr_sofa", 1080, 1920, SAMP)
    if want("lr_low"):
        drop_cams(); cam, _ = camera((2.0, -1.5, 0.42), (-1.2, 2.6, 1.7), lens=19, fstop=6.0)
        dutch(cam, 3)
        still("plate_lr_low", 1080, 1920, SAMP)
    if want("lr_table"):
        drop_cams(); camera((0.6, 0.3, 0.78), (0.86, 1.05, 0.62), lens=32, fstop=3.2)
        still("plate_lr_table", 1080, 1920, SAMP)

if any(want(n) for n in ("cab_wide", "cab_tray")):
    reset(1080, 1920, 30, 0.1, samples=SAMP, bloom=0.25, exposure=-0.4)
    cabin()
    if want("cab_wide"):
        camera((0.0, -2.4, 1.5), (0.0, 5.0, 1.15), lens=20, fstop=8.0)
        still("plate_cab_wide", 1080, 1920, SAMP)
    if want("cab_tray"):
        drop_cams(); camera((0.2, 1.35, 1.25), (1.1, 0.85, 0.92), lens=26, fstop=4.0)
        still("plate_cab_tray", 1080, 1920, SAMP)

if want("cutouts"):
    reset(800, 800, samples=32, transparent=True, bloom=0.2)
    world_hdri("studio", 0.6, backdrop=None)
    area_light((-2, -3, 3), (0, 0, 0), 600, 3, "#fff0dc", "k")
    area_light((2.5, 2.5, 2), (0, 0, 0), 300, 2, "#d0e8ff", "r")
    piv, earth = orrery((0, 0, 0), 1.0)
    piv.rotation_euler = (0, 0, math.radians(-30))
    sprite_camera((0, 0, 0.18), dist=1.5, height=0.5, lens=50, azimuth=-15)
    still("orrery", 800, 800, 32, transparent=True, crop=True)
