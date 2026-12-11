# Hook: push from behind the seats towards the windshield; the cloud deck streams past outside (the year flies by).
import os
exec(open(os.path.join(ROOT, "jobs/2026-12-11-a/shots/timekit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.2, exposure=0.0)
cockpit()
rig = empty((0, 0, 0), "cloudrig")
for o in list(bpy.data.objects):
    if o.name.startswith("cl") and o.type == "MESH":
        if o.location.y < 40:                 # never let a cloud drift into the cabin
            bpy.data.objects.remove(o)
        else:
            o.parent = rig
key(rig, 0, loc=(0, 0, 0), ease="LINEAR"); key(rig, DUR, loc=(0, -24, 0), ease="LINEAR")
cam, tgt = camera((0.3, -1.6, 1.5), (0.0, 3.0, 1.3), lens=19, fstop=8.0)
key(cam, 0, loc=(0.3, -1.6, 1.5)); key(cam, DUR, loc=(0.0, 0.7, 1.62))
key(tgt, 0, loc=(0.0, 3.0, 1.3)); key(tgt, DUR, loc=(-0.1, 4.0, 1.55))
