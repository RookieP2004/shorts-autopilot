# Inside the cutaway fridge: the camera glides along the icy evaporator coil at the top back while glowing blue
# refrigerant drops race through it and puff into gas (they swell and fade) as they soak up heat. Illustrative.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-27-a/shots/dinerkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=-1.1, motion_blur=False)
cutaway()
evap, comp, cond = loop_points()
liq = M("liq", "#bfeaff", emit="#4fc3ff", emit_strength=6)
gas = M("gas", "#e8f8ff", emit="#9fe0ff", emit_strength=3, alpha=0.5)
N = 18
for k in range(N):
    d = sphere(0.035, along(evap, k / N), material=liq if k % 3 else gas, seg=12)
    for j in range(13):
        t = DUR * j / 12
        f = (k / N + 0.22 * t / DUR) % 1.0
        s = 1.0 + 1.4 * f
        key(d, t, loc=along(evap, f), scale=s, ease="LINEAR")
# warm "heat" motes from the leftovers drift up into the coil
heat = M("mote", "#ffb070", emit="#ff8a3a", emit_strength=4)
for k in range(10):
    m = sphere(0.02, (-0.5 + 0.11 * k, -0.1, 1.15), material=heat, seg=8)
    key(m, 0, loc=(-0.5 + 0.11 * k, -0.15 + 0.03 * (k % 3), 1.1 + 0.04 * (k % 4)), ease="LINEAR")
    key(m, DUR, loc=(-0.45 + 0.1 * k, 0.4, 2.1 + 0.05 * (k % 3)), ease="LINEAR")
cam, tgt = camera((-0.9, -1.6, 1.9), (-0.3, 0.48, 2.1), lens=26, fstop=9.0)
key(cam, 0, loc=(-0.95, -1.7, 1.85)); key(cam, DUR, loc=(0.5, -1.2, 2.05))
key(tgt, 0, loc=(-0.4, 0.48, 2.05)); key(tgt, DUR, loc=(0.5, 0.48, 2.12))
