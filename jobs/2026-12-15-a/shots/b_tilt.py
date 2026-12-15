# The tilt: close on Earth, the Sun to the left. The camera arcs round; Earth's glowing axis leans 23.4 degrees from a
# white "straight up" line, the north half turned away from the Sun (darker), the south half in full sunlight.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-15-a/shots/seasonkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.45, exposure=0.25)
space(sun_loc=(-16, 3, 0), sun_r=3.2)
root, e = earth((0, 0, 0), r=1.0)
sunbeam(-10.0, 4.0)
key(e, 0, rot=(0, 0, 0), ease="LINEAR"); key(e, DUR, rot=(0, 0, 60), ease="LINEAR")
up = cylinder(0.012, 3.0, (0, 0, 0), material=glow("#ffffff", 2.0, "up_g"), verts=8, bevel=0, name="upright")
# arc between the straight-up line and the axis
for k in range(9):
    a = math.radians(TILT * k / 8)
    sphere(0.018, (1.35 * math.sin(a), 0, 1.35 * math.cos(a)), material=glow("#ffffff", 2.0, "arc_g"), seg=8)
cam, tgt = camera((1.5, -5.5, 0.4), (0, 0, 0.2), lens=40, fstop=0)
key(cam, 0, loc=(2.4, -5.6, 0.2)); key(cam, DUR, loc=(-0.6, -5.4, 1.4))
key(tgt, 0, loc=(0.1, 0, 0.1)); key(tgt, DUR, loc=(0.1, 0, 0.45))
