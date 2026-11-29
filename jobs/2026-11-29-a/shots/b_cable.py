# Along the sea floor: a low tracking shot beside the cable as glowing pulses overtake the camera and a repeater passes.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-11-29-a/shots/cablekit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.15)
seabed(seed=8, area=(-10, 10, -4, 60), rocks=70, kelp=100)
cable(-10, 70)
repeater(9.0)
pulses(-4, 40, 0.0, DUR * 0.9, n=7, gap=0.35)
fish(10, area=(-3, 3, 4, 20), zr=(1.0, 3.0), dur=DUR, seed=11)
cam, tgt = camera((1.3, -1.0, 0.7), (0.0, 6.0, 0.2), lens=26, fstop=4.0)
key(cam, 0, loc=(1.4, -1.5, 0.75), ease="LINEAR"); key(cam, DUR, loc=(1.1, 6.5, 0.55), ease="LINEAR")
key(tgt, 0, loc=(cable_x(4.0), 4.0, 0.2), ease="LINEAR"); key(tgt, DUR, loc=(cable_x(13.0), 13.0, 0.2), ease="LINEAR")
water_fog("#2a8fb0", 2.5, 20)
