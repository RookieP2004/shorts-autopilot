# Ved's desk: the printed page under the banker's lamp. The magnifying glass slides over it and the hidden dot grid
# lights up (ENLARGED), camera tilts down and pushes in. Illustrative.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-14-a/shots/printkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.2)
office()
P = (0.42, 1.22, 0.818)
pg = page(P, rot=(0, 0, 4), dots=False, w=0.3, name="macro_page")
dt, dm = dots_overlay((0, 0, 0.0008), (0, 0, 0), 0.3, name="macro_dots")
dt.parent = pg
kdots(dm, 0, 0.0); kdots(dm, 0.5, 0.0); kdots(dm, 1.3, 1.0); kdots(dm, DUR, 1.0)
mg = magnifier((0.75, 1.0, 0.92), r=0.1, rot_z=-25, name="macro_mag")
key(mg, 0, loc=(0.78, 0.98, 0.93)); key(mg, 1.4, loc=(0.44, 1.2, 0.9)); key(mg, DUR, loc=(0.4, 1.28, 0.895))
uv = spot_light((0.2, 0.9, 1.4), P, power=0, angle=45, color="#7080ff", name="uv")
klight(uv, 0, 0); klight(uv, 0.5, 0); klight(uv, 1.2, 120); klight(uv, DUR, 120)
cam, tgt = camera((0.2, 0.7, 1.3), P, lens=34, fstop=3.0)
key(cam, 0, loc=(0.18, 0.66, 1.32)); key(cam, DUR, loc=(0.32, 0.95, 1.08))
key(tgt, 0, loc=(0.44, 1.26, 0.82)); key(tgt, DUR, loc=(0.42, 1.24, 0.82))
