# 2026-11-30-a: "How do you hold your breath for 29 minutes?" (big-question, countdown; Mission-control Ved at DIVE CONTROL).
# Set: the indoor training pool hall (cream deck, turquoise water, lane ropes, a freediver floating face down, the
# BREATH HOLD 29:03 wall scoreboard, the DIVE CONTROL desk with three monitors). Plates: pw_wide (deck + pool + board),
# pw_desk (behind the desk, monitors close), pw_low (low along the pool edge towards the diver). Foreground: fg_pw_desk
# (the desk only, so Ved stands behind it). Cut-outs: spleen (thumbnail / payoff prop).
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-11-30-a/shots/poolkit.py")).read())


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


reset(1080, 1920, 30, 0.1, samples=32, bloom=0.25, exposure=0.05)
pool_hall()
desk = console()
camera((-1.2, -6.4, 2.0), (1.2, 6.0, 1.2), lens=22, fstop=8.0)
still("plate_pw_wide", 1080, 1920, 32)
drop_cams(); camera((-2.2, -3.2, 1.55), (-2.9, 1.6, 1.35), lens=26, fstop=5.0)
still("plate_pw_desk", 1080, 1920, 32)
still("fg_pw_desk", 1080, 1920, 32, only=[o for o in desk if o.name.startswith("desk")])
drop_cams(); camera((-1.6, -1.6, 0.5), (3.0, 8.0, 0.2), lens=24, fstop=6.0)
still("plate_pw_low", 1080, 1920, 32)

reset(800, 800, samples=40, transparent=True, bloom=0.3)
world_hdri("studio", 0.5, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.3), 500, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#ffc4cc", "r")
spleen((0, 0, 0.3))
for i, (x, z) in enumerate(((1.4, 1.0), (1.9, 0.6), (1.1, 1.4))):
    c = rbc((x, -0.4, z), 0.22); c.rotation_euler = (math.radians(60 + i * 20), math.radians(i * 30), 0)
sprite_camera((0.5, 0, 0.5), dist=7.5, height=1.2, lens=50, azimuth=-10)
still("spleen", 800, 800, 40, transparent=True, crop=True)
