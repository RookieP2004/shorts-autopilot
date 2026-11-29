# 2026-11-29-b: "What if you dropped 14 wolves into Yellowstone?" (what-if; Time-traveller Ved on a valley overlook).
# Set: timber viewing deck on the valley rim (railing, brass time ring, a big pocket watch on a lectern, trail sign); the
# autumn valley below with a river, willows, aspens, pines and snowy mountains. Plates: ov_wide, ov_watch (close on the
# watch), ov_low (low hero). Cut-out: one grey wolf (thumbnail).
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-11-29-b/shots/wolfkit.py")).read())


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


reset(1080, 1920, 30, 0.1, samples=32, bloom=0.2, exposure=0.05)
overlook()
camera((0.2, -5.4, 1.75), (0.2, 6.0, 0.7), lens=24, fstop=8.0)
still("plate_ov_wide", 1080, 1920, 32)
drop_cams(); camera((-1.15, -0.35, 1.6), (-1.6, 0.6, 1.08), lens=35, fstop=2.8)
still("plate_ov_watch", 1080, 1920, 32)
drop_cams(); cam, _ = camera((-1.0, -3.2, 0.45), (0.6, 4.0, 1.9), lens=22, fstop=6.0)
dutch(cam, 4)
still("plate_ov_low", 1080, 1920, 32)

reset(800, 800, samples=40, transparent=True, bloom=0.2)
world_hdri("studio", 0.4, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.6), 450, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.6), 350, 2, "#dbe8ff", "r")
r, t, l = quad("wolf", 1.0, "hero", seed=1)
r.rotation_euler = (0, 0, math.radians(-35))
for pv, ph in l:
    pv.rotation_euler = (0, math.radians(18 if ph == 0 else -14), 0)
sprite_camera((0, 0, 0.6), dist=3.2, height=0.5, lens=50, azimuth=-10)
still("wolf", 800, 800, 40, transparent=True, crop=True)
