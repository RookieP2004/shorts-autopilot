# Hook: along the glass test tank, an iceberg slides past the cutaway liner's bow; one compartment after another floods
# (six in all) while the camera tracks from the bow toward midships.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-20-a/shots/shipkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=-0.25)
h = hall(berg=True)
b = bpy.data.objects["berg"]
b.scale = (0.7, 0.7, 0.7)
key(b, 0, loc=(2.3, 1.3, 1.02), rot=(0, 0, 0), ease="LINEAR")
key(b, 2.4, loc=(0.35, 1.3, 1.0), rot=(0, 0, 25), ease="EASE_OUT")
key(b, DUR, loc=(0.0, 1.3, 1.0), rot=(0, 0, 32), ease="LINEAR")
for i in range(6):
    t0 = 0.35 + i * 0.3
    flood(h, i, t0, t0 + 0.7, 0.29)
cam, tgt = camera((1.9, 0.45, 1.5), (1.25, 1.6, 1.08), lens=24, fstop=5.6)
key(cam, 0, loc=(1.9, 0.45, 1.5)); key(cam, DUR, loc=(0.75, 0.3, 1.55))
key(tgt, 0, loc=(1.25, 1.6, 1.08)); key(tgt, DUR, loc=(0.55, 1.6, 1.08))
