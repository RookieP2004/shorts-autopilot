# 2026-12-15-a: "It's winter when Earth is CLOSEST to the Sun" (myth-bust; Ski-instructor Ved).
# Built from the November reference build jobs/2026-11-29-a (sets with wide / medium / close plates + cut-outs).
# Sets: the snowy ski village (SKI SCHOOL lodge, pines, ski rack, snowman, thermometer, LOW winter sun) and Summer Bay,
# an Australian beach in December (palms, lifeguard tower, umbrellas, surfboards, a little Christmas tree, HIGH sun).
# Plates: ski_wide, ski_med, ski_low, beach_wide. Cut-outs: globe (tilted desk globe), torch.
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-15-a/shots/seasonkit.py")).read())


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


reset(1080, 1920, 30, 0.1, samples=28, bloom=0.25, exposure=0.1)
ski_village()
camera((0.3, -4.8, 1.65), (0.3, 4.0, 1.55), lens=21, fstop=8.0)
still("plate_ski_wide", 1080, 1920, 28)
drop_cams(); camera((-1.2, -2.6, 1.45), (-0.6, 4.4, 1.6), lens=24, fstop=4.5)
still("plate_ski_med", 1080, 1920, 28)
drop_cams(); cam, _ = camera((1.4, -3.2, 0.35), (-1.0, 6.0, 2.4), lens=19, fstop=6.0)
dutch(cam, 3)
still("plate_ski_low", 1080, 1920, 28)

reset(1080, 1920, 30, 0.1, samples=28, bloom=0.25, exposure=0.0)
beach_set()
camera((0.0, -6.0, 1.7), (0.0, 4.0, 1.6), lens=20, fstop=8.0)
still("plate_beach_wide", 1080, 1920, 28)

# cut-outs
reset(900, 900, samples=36, transparent=True, bloom=0.2)
world_hdri("studio", 0.6, backdrop=None)
area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#d0e8ff", "r")
root, e = earth((0, 0, 0.55), r=0.35, tilt=TILT)
brass = metal("#d9a441", 0.3)
t = torus(0.42, 0.012, (0, 0, 0.55), (90, 0, 0), brass)
t.parent = root; t.location = (0, 0, 0); t.rotation_euler = (math.radians(90), 0, 0)
cylinder(0.02, 0.2, (0, 0, 0.1), material=brass, verts=12)
cylinder(0.16, 0.04, (0, 0, 0.02), material=wood("#7a4e2a", "#5a3a1e", name="base"), verts=32)
sprite_camera((0, 0, 0.45), dist=2.0, height=0.25, lens=50, azimuth=-10)
still("globe", 900, 900, 36, transparent=True, crop=True)
