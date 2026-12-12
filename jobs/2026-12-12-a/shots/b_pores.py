# "Oxygen slips in through tiny holes": from inside the packet, the porous fabric wall glows with cold daylight and
# oxygen molecules stream through the holes toward the grains while the camera eases back and down.
import os, random
exec(open(os.path.join(ROOT, "jobs/2026-12-12-a/shots/warmkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.0)
packet_inside(n_iron=160, seed=5, area=(-2.4, 2.4, -0.5, 3.4), dur=DUR)
rnd = random.Random(2)
wy = 3.4 + 0.6
for i in range(34):
    t0 = rnd.uniform(-0.4, DUR - 1.0)
    x, z = rnd.uniform(-1.6, 1.6), rnd.uniform(0.9, 3.0)
    m = o2((x, wy + 0.2, z), name=f"o2_{i}")
    m.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
    end = (x * 0.6 + rnd.uniform(-0.3, 0.3), rnd.uniform(0.4, 2.0), rnd.uniform(0.25, 0.7))
    key(m, 0, loc=(x, wy + 0.2, z), ease="LINEAR")
    key(m, max(0.0, t0), loc=(x, wy + 0.2, z), ease="LINEAR")
    key(m, t0 + 1.6, loc=end, rot=(rnd.uniform(90, 400), rnd.uniform(90, 300), 0), ease="EASE_OUT")
cam, tgt = camera((0.0, -0.6, 1.0), (0.0, 4.0, 1.9), lens=22, fstop=4.0)
key(cam, 0, loc=(0.3, 0.9, 1.5)); key(cam, DUR, loc=(-0.3, -0.9, 0.9))
key(tgt, 0, loc=(0.2, 4.0, 2.0)); key(tgt, DUR, loc=(-0.1, 3.4, 1.2))
