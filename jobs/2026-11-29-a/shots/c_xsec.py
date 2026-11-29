# Scale zoom: a cut piece of cable beside a garden hose (same size), then the camera pushes into the glowing glass core.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-11-29-a/shots/cablekit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.45, exposure=0.1)
world_hdri("studio", 0.35, backdrop=None)
world_color("#163a52", 0.6)
floor("#1d4a63", rough=0.5)
area_light((-3, -4, 4), (0, 0, 0.6), 900, 4, "#fff0dc", "key")
area_light((3, -2, 2.5), (0, 0, 0.6), 500, 2, "#9fe3ff", "rim")
cross_section((0.0, 0.0, 0.6), length=1.6)
garden_hose((1.35, 0.0, 0.5), length=1.6)
cam, tgt = camera((1.2, -4.2, 1.5), (0.65, 0.0, 0.58), lens=40, fstop=5.6)
key(cam, 0, loc=(1.3, -4.4, 1.4)); key(cam, DUR * 0.4, loc=(0.6, -3.2, 1.1)); key(cam, DUR, loc=(0.02, -0.75, 0.62))
key(tgt, 0, loc=(0.65, 0.0, 0.55)); key(tgt, DUR * 0.4, loc=(0.4, 0.0, 0.58)); key(tgt, DUR, loc=(0.0, 0.0, 0.6))
