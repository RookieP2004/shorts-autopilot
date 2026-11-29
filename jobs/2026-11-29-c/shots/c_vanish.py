# "Most fake shops vanish within two weeks": a field of pop-up stores; one by one their signs die and 17 of 20 sink into
# the grid, leaving three; the camera drifts in across the emptying lot.
import os, random
exec(open(os.path.join(ROOT, "jobs/2026-11-29-c/shots/shopkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.2)
world_color("#2a2470", 1.0)
grid_floor()
area_light((-5, -6, 7), (0, 3, 0), 3500, 8, "#ffe6c8", "key")
area_light((6, 6, 5), (0, 3, 0), 1500, 6, "#ff7ac0", "rim")
rnd = random.Random(9)
spots = [(x * 1.7 + rnd.uniform(-0.2, 0.2), y * 1.8 + rnd.uniform(-0.2, 0.2)) for y in range(0, 5) for x in range(-2, 2)]
keep = {3, 9, 14}
order = [i for i in range(len(spots)) if i not in keep]
rnd.shuffle(order)
when = {i: 0.5 + k * (DUR - 1.2) / len(order) for k, i in enumerate(order)}
for i, (x, y) in enumerate(spots):
    r, sg = store((x + 0.85, y, 0), seed=i + 3)
    if i in when:
        t = when[i]
        key(r, t, loc=(x + 0.85, y, 0), scale=(1, 1, 1))
        key(r, t + 0.12, scale=(1.08, 1.08, 1.08))
        key(r, t + 0.45, loc=(x + 0.85, y, -0.9), scale=(0.001, 0.001, 0.001))
cam, tgt = camera((-0.4, -4.2, 3.2), (0.4, 3.5, 0.3), lens=26, fstop=7.0)
key(cam, 0, loc=(-0.6, -4.6, 3.4)); key(cam, DUR, loc=(0.2, -3.0, 2.4))
key(tgt, 0, loc=(0.4, 3.5, 0.3)); key(tgt, DUR, loc=(0.6, 3.0, 0.2))
