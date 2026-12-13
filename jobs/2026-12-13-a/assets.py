# 2026-12-13-a: "Does closing apps save battery?" (myth-bust, countdown of three exhibits; Judge Ved in his courtroom).
# Built from the November reference build jobs/2026-11-30-a (sets with wide / medium / close plates + cut-outs).
# Sets: the COURT OF EVERYDAY MYTHS (bench, gavel, witness stand, jury box, evidence table with a giant phone, pews)
# and a bedroom at night (bed, nightstand with a glowing phone, lamp, moonlit window).
# Plates: court_wide, court_bench (low, from beside the bench), court_evidence (the giant phone close), bed_wide, bed_close.
# Cut-outs: appblock (a frosted, paused app), gavel.
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-13-a/shots/courtkit.py")).read())


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


reset(1080, 1920, 30, 0.1, samples=32, bloom=0.25, exposure=-0.25)
courtroom()
camera((0.3, -4.9, 1.75), (0.0, 2.6, 1.3), lens=17, fstop=8.0)
still("plate_court_wide", 1080, 1920, 32)
drop_cams(); camera((2.0, -0.4, 0.5), (0.1, 3.0, 1.95), lens=19, fstop=6.0)
still("plate_court_bench", 1080, 1920, 32)
drop_cams(); camera((0.35, -2.45, 1.4), (-1.05, -0.55, 1.08), lens=24, fstop=4.0)
still("plate_court_evidence", 1080, 1920, 32)

reset(1080, 1920, 30, 0.1, samples=32, bloom=0.3, exposure=0.1)
bedroom()
camera((1.7, -2.0, 1.55), (-0.5, 2.2, 0.75), lens=20, fstop=8.0)
still("plate_bed_wide", 1080, 1920, 32)
drop_cams(); camera((0.75, 1.75, 1.0), (0.3, 2.5, 0.64), lens=30, fstop=2.8)
still("plate_bed_close", 1080, 1920, 32)

# cut-outs
reset(800, 800, samples=40, transparent=True, bloom=0.2)
world_hdri("studio", 0.6, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#bfe0ff", "r")
b = app_block("chat", (0, 0, 0.4), size=0.6, face_rot=0, frost=True, name="cut_app")
b.rotation_euler = (0, 0, math.radians(-18))
sprite_camera((0, 0, 0.4), dist=3.0, height=0.6, lens=50, azimuth=-14)
still("appblock", 800, 800, 40, transparent=True, crop=True)

reset(800, 800, samples=40, transparent=True, bloom=0.2)
world_hdri("studio", 0.6, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#ffd0b0", "r")
g = gavel((0, -0.2, 0.3), rot_z=-60)
g.rotation_euler = (math.radians(-20), 0, math.radians(-60))
sprite_camera((0.1, 0.1, 0.3), dist=2.0, height=0.6, lens=50, azimuth=-10)
still("gavel", 800, 800, 40, transparent=True, crop=True)
