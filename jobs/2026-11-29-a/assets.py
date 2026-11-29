# 2026-11-29-a: "The internet isn't in space" (myth-bust; Magician Ved on a seaside boardwalk reveals the trick).
# Set: plank boardwalk by a bright sea, railing with bunting, lamppost, Ved's round magic table (red cloth, gold trim,
# top hat, a deck and a fanned spread of cards). Plates: board_wide, board_table (close on the table), board_low (low hero).
# Cut-outs: the cable cross-section (thumbnail), the top hat.
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-11-29-a/shots/cablekit.py")).read())


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


reset(1080, 1920, 30, 0.1, samples=40, bloom=0.2, exposure=0.0)
boardwalk()
camera((-0.2, -4.6, 1.6), (0.3, 4.0, 1.25), lens=24, fstop=8.0)
still("plate_board_wide", 1080, 1920, 40)
drop_cams(); camera((0.4, 0.6, 1.5), (1.15, 2.2, 0.9), lens=30, fstop=4.0)
still("plate_board_table", 1080, 1920, 40)
drop_cams(); cam, _ = camera((-1.2, -2.6, 0.45), (0.4, 4.0, 1.9), lens=22, fstop=6.0)
dutch(cam, 4)
still("plate_board_low", 1080, 1920, 40)

reset(800, 800, samples=40, transparent=True, bloom=0.3)
world_hdri("studio", 0.4, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0), 500, 3, "#fff0dc", "k")
area_light((2.5, -1, 2), (0, 0, 0), 300, 2, "#dbe8ff", "r")
cross_section((0, 0, 0), length=1.4)
sprite_camera((0, 0.3, 0), dist=2.4, height=0.5, lens=50, azimuth=-25)
still("xsec", 800, 800, 40, transparent=True, crop=True)
