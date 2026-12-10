# 2026-12-10-a: "Why a sprinter can't win a marathon" (big-question, versus; Teacher Ved runs a PE + biology class).
# Sets: the school running track (red lanes, starting blocks, FINISH arch, bleachers, SPRINT vs MARATHON board) and the
# biology classroom (chalkboard with fibre bundles, desks, windows). Plates: track_wide, track_start (low by the blocks),
# track_finish (under the arch), class_wide, class_board. Cut-outs: drumstick (dark meat), breast (white meat).
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-10-a/shots/trackkit.py")).read())


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


reset(1080, 1920, 30, 0.1, samples=32, bloom=0.2, exposure=0.05)
track_stadium()
camera((-1.2, -9.5, 2.3), (0.6, 14.0, 1.2), lens=22, fstop=8.0)
still("plate_track_wide", 1080, 1920, 32)
drop_cams(); camera((2.6, -3.4, 0.75), (-0.6, 5.0, 0.7), lens=24, fstop=5.6)
still("plate_track_start", 1080, 1920, 32)
drop_cams(); camera((0.8, 21.0, 1.3), (0.0, 32.0, 2.9), lens=22, fstop=8.0)
still("plate_track_finish", 1080, 1920, 32)

reset(1080, 1920, 30, 0.1, samples=32, bloom=0.2, exposure=0.05)
classroom()
camera((1.0, -3.6, 1.75), (0.0, 5.8, 1.55), lens=22, fstop=8.0)
still("plate_class_wide", 1080, 1920, 32)
drop_cams(); camera((-0.9, 1.6, 1.55), (0.3, 5.8, 1.75), lens=24, fstop=6.0)
still("plate_class_board", 1080, 1920, 32)

reset(800, 800, samples=40, transparent=True, bloom=0.2)
world_hdri("studio", 0.6, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.6), 600, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.6), 300, 2, "#ffe4c4", "r")
drumstick((0, 0, 0.5))
sprite_camera((0, 0, 0.95), dist=5.0, height=0.6, lens=50, azimuth=-15)
still("drumstick", 800, 800, 40, transparent=True, crop=True)

reset(800, 800, samples=40, transparent=True, bloom=0.2)
world_hdri("studio", 0.6, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#ffe4c4", "r")
breast((0, 0, 0.3))
sprite_camera((0, 0, 0.3), dist=4.6, height=1.6, lens=50, azimuth=-15)
still("breast", 800, 800, 40, transparent=True, crop=True)
