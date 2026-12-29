# Hook: polar night at the herders' camp. The camera glides low over the snow toward one reindeer by the lantern; it
# lifts its head from the lichen and its eyes shine blue. Our own set.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-29-a/shots/herdkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.25)
camp("winter")
herd_mats("winter", glow=7.0)
root, torso, legs = reindeer(-0.6, 3.2, -90, s=0.72, seed=3, name="hero")
key(torso, 0, rot=(0, 10, 0)); key(torso, DUR * 0.35, rot=(0, 10, 0)); key(torso, DUR * 0.7, rot=(0, -4, 0)); key(torso, DUR, rot=(0, -3, 0))
cam, tgt = camera((0.4, -2.6, 1.05), (-0.6, 2.3, 1.15), lens=26, fstop=4.0)
key(cam, 0, loc=(0.4, -2.6, 1.05)); key(cam, DUR, loc=(-0.35, 0.9, 1.3))
key(tgt, 0, loc=(-0.6, 2.3, 1.0)); key(tgt, DUR, loc=(-0.6, 2.35, 1.3))
