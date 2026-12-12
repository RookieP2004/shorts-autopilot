# 2026-12-12-a: "How does a hand warmer get hot?" (big-question, inside the machine; late-night radio host Ved).
# Sets: the radio booth (ON AIR light, boom mic, mixing desk, LINE 1 CHICAGO caller screen, foam walls, window onto a
# snowy night city) and a snowy street at dusk (bus shelter, lamp, shop fronts, a bike with a rusty chain).
# Plates: booth_wide, booth_mic, booth_low, st_wide, st_low. Cut-outs: packet (the hand warmer).
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-12-a/shots/warmkit.py")).read())


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


reset(1080, 1920, 30, 0.1, samples=32, bloom=0.25, exposure=0.0)
radio_booth()
camera((0.6, -3.7, 1.55), (-0.1, 2.6, 1.25), lens=19, fstop=8.0)
still("plate_booth_wide", 1080, 1920, 32)
drop_cams(); camera((0.25, 0.55, 1.4), (-0.85, 2.6, 1.3), lens=26, fstop=4.5)
still("plate_booth_mic", 1080, 1920, 32)
drop_cams(); camera((1.6, -2.4, 0.45), (-0.4, 2.6, 1.75), lens=19, fstop=6.0)
still("plate_booth_low", 1080, 1920, 32)

reset(1080, 1920, 30, 0.1, samples=32, bloom=0.25, exposure=-0.1)
winter_street()
camera((0.2, -6.5, 1.6), (0.0, 3.0, 1.5), lens=22, fstop=8.0)
still("plate_st_wide", 1080, 1920, 32)
drop_cams(); camera((4.4, -2.8, 0.55), (1.8, 2.6, 1.3), lens=20, fstop=6.0)
still("plate_st_low", 1080, 1920, 32)

# cut-outs
reset(800, 800, samples=40, transparent=True, bloom=0.2)
world_hdri("studio", 0.6, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#ffd0b0", "r")
packet((0, 0, 0.4), rot=(0, 0, 0), w=0.9)
sprite_camera((0, 0, 0.4), dist=3.0, height=0.5, lens=50, azimuth=-18)
still("packet", 800, 800, 40, transparent=True, crop=True)

