# Inside you: the camera glides down a bright blood vessel; red blood cells stream past; old dark cells shrink away
# and fresh bright ones pop in (cells being replaced).
import os, math, random
exec(open(os.path.join(ROOT, "jobs/2026-12-16-a/shots/shipkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=0.1)
body_tunnel()
rnd = random.Random(3)
for i in range(46):
    y = rnd.uniform(1.0, 26.0)
    r = rnd.uniform(0.0, 2.6); a = rnd.uniform(0, 2 * math.pi)
    loc = (r * math.cos(a), y, r * math.sin(a))
    old = i % 4 == 0
    c = rbc(loc, 0.42, name=f"rbc{i}", color="#7c2a33" if old else "#e0283f")
    rot0 = (rnd.uniform(0, 180), rnd.uniform(0, 180), 0)
    end = (loc[0] + rnd.uniform(-0.4, 0.4), loc[1] - rnd.uniform(1.5, 3.0), loc[2] + rnd.uniform(-0.4, 0.4))
    rot1 = (rot0[0] + rnd.uniform(60, 200), rot0[1] + rnd.uniform(40, 160), rnd.uniform(0, 90))
    key(c, 0, loc=loc, rot=rot0, ease="LINEAR"); key(c, DUR, loc=end, rot=rot1, ease="LINEAR")
    if old:                                          # an old cell retires and a new one takes its place
        t = rnd.uniform(0.6, DUR - 1.0)
        key(c, t, scale=(1, 1, 1)); key(c, t + 0.35, scale=(0.01, 0.01, 0.01))
        n = rbc(loc, 0.42, name=f"new{i}", color="#ff3a55")
        key(n, 0, loc=loc, rot=rot0, ease="LINEAR"); key(n, DUR, loc=end, rot=rot1, ease="LINEAR")
        key(n, 0.01, scale=(0.01, 0.01, 0.01)); key(n, t + 0.2, scale=(0.01, 0.01, 0.01))
        key(n, t + 0.5, scale=(1.15, 1.15, 1.15)); key(n, t + 0.65, scale=(1, 1, 1))
cam, tgt = camera((0.4, -3.0, 0.3), (0.0, 6.0, 0.0), lens=24, fstop=4.0)
key(cam, 0, loc=(0.5, -3.0, 0.4)); key(cam, DUR, loc=(-0.3, 4.0, -0.2))
key(tgt, 0, loc=(0.0, 6.0, 0.0)); key(tgt, DUR, loc=(0.4, 16.0, 0.3))
