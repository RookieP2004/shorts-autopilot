# The flashlight test: two identical torches over a grid on a table. The left one shines straight down: a small, bright
# circle. The right one tilts to a low angle: the same light stretches into a long, dimmer patch. Camera pushes in.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-15-a/shots/seasonkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=0.0)
demo_table()
left, _ = torch("torch_l")
left.location = (-0.72, 0, 0.9)
right, _ = torch("torch_r")
key(right, 0, loc=(0.55, 0, 0.9), rot=(0, 0, 0))
key(right, 0.3, loc=(0.55, 0, 0.9), rot=(0, 0, 0))
key(right, 1.9, loc=(1.3, 0, 0.62), rot=(0, 60, 0))
key(right, DUR, loc=(1.34, 0, 0.6), rot=(0, 62, 0), ease="LINEAR")
# brighter room so the frame never reads as black
area_light((0, -2, 3.5), (0, 0, 0), 260, 5, "#c8d4ee", "room_key")
cam, tgt = camera((0.2, -2.7, 2.0), (0.1, 0, 0.25), lens=28, fstop=4.0)
key(cam, 0, loc=(0.25, -2.8, 2.05)); key(cam, DUR, loc=(0.15, -2.4, 1.75))
key(tgt, 0, loc=(0.1, 0.0, 0.3)); key(tgt, DUR, loc=(0.05, 0.1, 0.1))
