# 2026-12-11-a: "Why did 2026 fly by?" (big-question, scale zoom; Captain Ved flies the year).
# Sets: Captain Ved's flight deck (seats, yokes, pedestal, YEAR 2026 screen, overhead panel, sky over a cloud deck) and the
# memory archive (the November library re-dressed: AGE 7 packed shelves vs AGE 40 sparse grey shelves, ledger
# MEMORIES 2026). Plates: ck_wide, ck_dash, ck_low, lib_wide, lib_desk, lib_low. Cut-outs: cake (5 slices), book.
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-11-a/shots/timekit.py")).read())


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


reset(1080, 1920, 30, 0.1, samples=32, bloom=0.2, exposure=0.0)
cockpit()
camera((0.3, -1.5, 1.55), (0.0, 3.0, 1.3), lens=19, fstop=8.0)
still("plate_ck_wide", 1080, 1920, 32)
drop_cams(); camera((-0.45, 0.75, 1.45), (-0.3, 2.3, 0.98), lens=24, fstop=5.0)
still("plate_ck_dash", 1080, 1920, 32)
drop_cams(); camera((0.75, -0.7, 0.55), (-0.1, 2.6, 1.85), lens=19, fstop=6.0)
still("plate_ck_low", 1080, 1920, 32)

reset(1080, 1920, 30, 0.1, samples=40, bloom=0.2, exposure=0.0)
memory_archive()
camera((0.0, -3.2, 1.55), (0.0, 4.0, 1.45), lens=22, fstop=8.0)
still("plate_lib_wide", 1080, 1920, 40)
drop_cams(); camera((0.6, -0.9, 1.55), (1.3, 0.45, 0.9), lens=30, fstop=4.0)
still("plate_lib_desk", 1080, 1920, 40)
drop_cams(); cam, _ = camera((-0.9, -2.2, 0.5), (0.2, 3.0, 1.9), lens=22, fstop=6.0)
dutch(cam, 4)
for o in bpy.data.objects:          # the AGE 40 sign + cords would be cut by the frame edge in this angle (lesson 12-10)
    if abs(o.location.x - 1.25) < 0.5 and abs(o.location.y - 1.0) < 0.15 and o.location.z > 3.0:
        o.hide_render = True
still("plate_lib_low", 1080, 1920, 40)

# cut-outs
reset(800, 800, samples=40, transparent=True, bloom=0.2)
cake_stage()
bpy.data.objects["table"].hide_render = True
hero, roots = life_cake(5, 0)
hero.location = (0.25, -0.12, 0.0)
sprite_camera((0, 0, 0.3), dist=4.4, height=2.4, lens=50, azimuth=-15)
still("cake", 800, 800, 40, transparent=True, crop=True)

reset(800, 800, samples=40, transparent=True, bloom=0.2)
world_hdri("studio", 0.6, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
box((0.34, 0.08, 0.5), (0, 0, 0.25), (0, 0, 20), material=M("bookY", "#c8322b", rough=0.45), bevel=0.012)
box((0.3, 0.085, 0.46), (0.025, 0.0, 0.25), (0, 0, 20), material=M("pages", "#fff7e6", rough=0.8), bevel=0.004)
sprite_camera((0, 0, 0.25), dist=2.2, height=0.6, lens=50, azimuth=-25)
still("book", 800, 800, 40, transparent=True, crop=True)
