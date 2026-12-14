# The copy shop: a play-money 20 on the copier glass (lid open). A scan light sweeps across, the five hidden yellow 20s
# light up one by one in gold rings (the ring pattern), and the screen flips from READY to CANNOT COPY. Illustrative.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-14-a/shots/printkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=-0.35)
ca = copy_shop(lid_open=True, screen="ready")
gx, gy = ca["glass"]
gz = ca["glass_z"]
BW = 0.46
bill((gx, gy, gz + 0.002), rot=(0, 0, 0), w=BW, name="glass_bill")
bar = box((0.025, 0.58, 0.012), (gx - 0.4, gy, gz + 0.02), material=M("scanbar", "#9ff3ff", emit="#9ff3ff", emit_strength=9), bevel=0.003)
key(bar, 0, loc=(gx - 0.4, gy, gz + 0.02), ease="LINEAR"); key(bar, 1.9, loc=(gx + 0.36, gy, gz + 0.02), ease="LINEAR")
key(bar, 2.0, loc=(gx + 0.36, gy, gz + 0.02), scale=(1, 1, 1), ease="LINEAR"); key(bar, 2.05, scale=(0.001, 0.001, 0.001), ease="LINEAR")
rings = ring_markers((gx, gy), BW, 680 / 1600, gz + 0.006)
for i, (r, m) in enumerate(rings):
    u = [0.60, 0.665, 0.70, 0.765, 0.735][i]
    t = 0.05 + 1.9 * (u * BW - BW / 2 + 0.4) / 0.76
    kemit(m, 0, 0.0); kemit(m, t, 0.0); kemit(m, t + 0.15, 12.0); kemit(m, DUR, 8.0)
    s0 = tuple(r.scale)
    key(r, 0, scale=(0.001,) * 3, ease="LINEAR"); key(r, t, scale=(0.001,) * 3); key(r, t + 0.18, scale=(1.2, 1.2, 1.2)); key(r, t + 0.3, scale=(1, 1, 1))
key(ca["screen"]["ready"], 0, hide_render=False, ease="LINEAR"); key(ca["screen"]["ready"], 2.2, hide_render=True, ease="LINEAR")
key(ca["screen"]["stop"], 0, hide_render=True, ease="LINEAR"); key(ca["screen"]["stop"], 2.2, hide_render=False, ease="LINEAR")
red = area_light((gx + 0.4, gy - 0.6, gz + 0.5), (gx + 0.3, gy - 0.4, gz), 0, 0.6, "#ff3b3b", "redflash")
klight(red, 0, 0); klight(red, 2.15, 0); klight(red, 2.3, 14); klight(red, DUR, 9)
cam, tgt = camera((gx + 0.3, gy - 1.2, gz + 0.95), (gx + 0.15, gy - 0.2, gz), lens=26, fstop=4.0)
key(cam, 0, loc=(gx + 0.3, gy - 1.3, gz + 1.02)); key(cam, DUR, loc=(gx + 0.3, gy - 1.08, gz + 0.82))
key(tgt, 0, loc=(gx + 0.16, gy - 0.18, gz)); key(tgt, DUR, loc=(gx + 0.24, gy - 0.24, gz + 0.01))
