# The junk drawer: the camera cranes down into an open kitchen drawer while gift cards tumble in on top of the old ones.
import os, math, random
exec(open(os.path.join(ROOT, "jobs/2026-12-17-a/shots/giftkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=0.1)
kitchen(drawer_cards=True)
rnd = random.Random(21)
dz = 0.62
for k in range(6):
    x, y = rnd.uniform(-0.15, 0.15), rnd.uniform(0.92, 1.2)
    zr = rnd.uniform(-40, 40)
    t = 0.1 + k * 0.26
    g = gift_card((x, y, 1.9), rot=(rnd.uniform(-60, 60), rnd.uniform(-40, 40), zr), w=0.19, i=k + 2, name=f"fall{k}")
    key(g, 0, loc=(x, y, 1.5), rot=(40, 30, zr), scale=(0.001, 0.001, 0.001), ease="LINEAR")
    key(g, t, loc=(x, y, 1.5), rot=(40, 30, zr), scale=(0.001, 0.001, 0.001), ease="LINEAR")
    key(g, t + 0.05, scale=(1, 1, 1), ease="LINEAR")
    key(g, t + 0.45, loc=(x, y, dz + 0.14 + 0.008 * k), rot=(rnd.uniform(-5, 5), rnd.uniform(-5, 5), zr + 30), ease="EASE_IN")
    key(g, t + 0.55, loc=(x, y, dz + 0.13 + 0.008 * k))
cam, tgt = camera((0.0, -0.9, 1.75), (0.0, 1.1, 0.75), lens=26, fstop=4.0)
key(cam, 0, loc=(0.05, -0.9, 1.75)); key(cam, DUR, loc=(0.0, 0.2, 1.38))
key(tgt, 0, loc=(0.0, 1.15, 0.78)); key(tgt, DUR, loc=(0.0, 1.06, 0.63))
