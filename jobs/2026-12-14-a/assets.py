# 2026-12-14-a: "Your color printer may be signing every page" (big-question told as a case; Detective Ved).
# Built from the November reference build jobs/2026-11-29-a (sets with wide / medium / close plates + cut-outs).
# Sets: Detective Ved's office (desk, banker's lamp, corkboard case wall, colour laser printer, blind-stripe light) and the
# QUICK COPY shop (two copiers, counter, paper shelves, shop window). Plates: office_wide, office_desk, office_low,
# shop_wide, shop_copier. Cut-outs: bill (play money), magnifier, laser (the printer).
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-14-a/shots/printkit.py")).read())


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


reset(1080, 1920, 30, 0.1, samples=28, bloom=0.25, exposure=0.15)
office()
camera((0.5, -2.6, 1.6), (0.0, 2.2, 1.05), lens=18, fstop=8.0)
still("plate_office_wide", 1080, 1920, 28)
drop_cams(); camera((-0.7, -1.3, 1.55), (0.1, 1.9, 1.25), lens=24, fstop=4.0)
still("plate_office_desk", 1080, 1920, 28)
drop_cams(); camera((1.9, -1.3, 0.45), (-0.6, 2.6, 1.75), lens=19, fstop=6.0)
still("plate_office_low", 1080, 1920, 28)

reset(1080, 1920, 30, 0.1, samples=28, bloom=0.25, exposure=-0.1)
copy_shop()
camera((0.6, -4.0, 1.55), (-0.3, 2.5, 1.0), lens=18, fstop=8.0)
still("plate_shop_wide", 1080, 1920, 28)
drop_cams(); camera((0.6, 0.5, 1.5), (-1.4, 2.5, 0.8), lens=22, fstop=5.0)
still("plate_shop_copier", 1080, 1920, 28)

# cut-outs
reset(900, 900, samples=36, transparent=True, bloom=0.2)
world_hdri("studio", 0.6, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#d0e8ff", "r")
bill((0, 0, 0.3), rot=(62, 0, -14), w=0.62, bend=12)
sprite_camera((0, 0, 0.3), dist=1.5, height=0.15, lens=50, azimuth=-8)
still("bill", 900, 900, 36, transparent=True, crop=True)

reset(700, 700, samples=36, transparent=True, bloom=0.2)
world_hdri("studio", 0.6, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#ffd0b0", "r")
m = magnifier((0, 0, 0.3), r=0.12, rot_z=-35)
m.rotation_euler = (math.radians(60), 0, math.radians(-35))
sprite_camera((0.08, 0, 0.3), dist=1.1, height=0.2, lens=50, azimuth=-5)
still("magnifier", 700, 700, 36, transparent=True, crop=True)

reset(800, 800, samples=36, transparent=True, bloom=0.2)
world_hdri("studio", 0.6, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#d0e8ff", "r")
laser_printer((0, 0, 0))
page((-0.02, -0.12, 0.34), rot=(-8, 0, 0), dots=False, w=0.2)
sprite_camera((0, 0, 0.18), dist=1.3, height=0.5, lens=50, azimuth=-28)
still("laser", 800, 800, 36, transparent=True, crop=True)
