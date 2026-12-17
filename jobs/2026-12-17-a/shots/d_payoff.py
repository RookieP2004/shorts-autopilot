# Payoff: the camera arcs slowly over the open junk drawer, past the forgotten gift cards, while the top card slides
# out toward the viewer (check your drawer).
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-17-a/shots/giftkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=0.1)
kitchen(drawer_cards=True)
dz = 0.62
g = gift_card((0.0, 1.0, dz + 0.16), rot=(0, 0, -10), w=0.21, i=0, name="hero")
key(g, 0, loc=(0.0, 1.05, dz + 0.15), rot=(0, 0, -14))
key(g, 0.4, loc=(0.0, 1.05, dz + 0.15), rot=(0, 0, -14))
key(g, 1.6, loc=(0.0, 0.62, dz + 0.42), rot=(55, 0, 0))
key(g, DUR, loc=(0.0, 0.6, dz + 0.45), rot=(60, 0, 3))
cam, tgt = camera((-0.5, 0.0, 1.35), (0.0, 0.9, 0.75), lens=26, fstop=4.0)
key(cam, 0, loc=(-0.45, -0.05, 1.4)); key(cam, DUR, loc=(0.4, 0.05, 1.3))
key(tgt, 0, loc=(-0.02, 0.95, 0.72)); key(tgt, DUR, loc=(0.02, 0.8, 0.85))
