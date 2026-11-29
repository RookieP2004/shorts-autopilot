# "A new fake store every three minutes": tiny pop-up web stores spring up one after another across a glowing blue grid
# while the camera cranes up and back over the growing market.
import os, random
exec(open(os.path.join(ROOT, "jobs/2026-11-29-c/shots/shopkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.2)
world_color("#2a2470", 1.0)
grid_floor()
area_light((-5, -6, 7), (0, 3, 0), 3500, 8, "#ffe6c8", "key")
area_light((6, 6, 5), (0, 3, 0), 1500, 6, "#ff7ac0", "rim")
rnd = random.Random(4)
spots = [(x * 1.6 + rnd.uniform(-0.25, 0.25), y * 1.7 + rnd.uniform(-0.2, 0.2)) for y in range(0, 7) for x in range(-3, 4)]
spots.sort(key=lambda p: (abs(p[0]) + p[1] * 0.8))
for i, (x, y) in enumerate(spots):
    r, _ = store((x, y, 0), seed=i)
    pop_store(r, 0.15 + i * (DUR - 0.6) / len(spots), 0.3)
cam, tgt = camera((0.4, -2.6, 1.1), (0.0, 1.5, 0.5), lens=24, fstop=6.0)
key(cam, 0, loc=(0.4, -2.6, 1.1)); key(cam, DUR, loc=(0.8, -6.5, 5.8))
key(tgt, 0, loc=(0.0, 1.5, 0.5)); key(tgt, DUR, loc=(0.0, 5.0, 0.0))
