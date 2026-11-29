# Hook: the camera sinks from open teal water down onto the sea floor and finds the cable, light racing along it.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-11-29-a/shots/cablekit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.15)
seabed(seed=3, area=(-12, 12, -6, 50), rocks=60, kelp=90)
cable(-10, 60)
repeater(14.0)
pulses(-6, 40, 0.3, DUR + 0.6, n=5, gap=0.5)
fish(16, area=(-4, 4, 2, 18), zr=(1.2, 4.5), dur=DUR)
cam, tgt = camera((0.4, -3.0, 7.5), (0.2, 6.0, 2.5), lens=24, fstop=5.6)
key(cam, 0, loc=(0.6, -3.5, 7.0)); key(cam, DUR, loc=(1.1, -2.0, 0.9))
key(tgt, 0, loc=(0.0, 8.0, 3.5)); key(tgt, DUR, loc=(cable_x(5.0), 5.0, 0.15))
water_fog("#2a8fb0", 4, 24)
