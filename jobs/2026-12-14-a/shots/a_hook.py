# Hook: in Ved's office a page slides out of the colour laser printer; a blue light comes on and a grid of yellow dots
# lights up across the page (ENLARGED: real dots are ~0.1 mm and pale yellow). Camera pushes in on the page.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-14-a/shots/printkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.15)
office()
pg = page((-1.92, 2.2, 1.082), rot=(-4, 0, 0), dots=False, w=0.2, name="hook_page")
dt, dm = dots_overlay((0, 0, 0.0008), (0, 0, 0), 0.2, name="hook_dots")
dt.parent = pg
key(pg, 0, loc=(-1.92, 2.2, 1.082), ease="LINEAR")
key(pg, 1.0, loc=(-1.92, 1.93, 1.09))
kdots(dm, 0, 0.0); kdots(dm, 1.2, 0.0); kdots(dm, 2.0, 1.0); kdots(dm, DUR, 1.0)
uv = spot_light((-1.6, 1.6, 1.7), (-1.92, 1.95, 1.08), power=0, angle=40, color="#6a7bff", name="uv")
klight(uv, 0, 0); klight(uv, 1.1, 0); klight(uv, 1.6, 180); klight(uv, DUR, 180)
cam, tgt = camera((-1.35, 1.05, 1.5), (-1.92, 2.0, 1.08), lens=32, fstop=3.2)
key(cam, 0, loc=(-1.3, 1.0, 1.52)); key(cam, DUR, loc=(-1.8, 1.62, 1.33))
key(tgt, 0, loc=(-1.92, 2.05, 1.08)); key(tgt, DUR, loc=(-1.92, 1.92, 1.085))
