# "A powder is millions of tiny grains, all rusting at once": start on one rusting grain, pull up and back until the
# whole floor of grains glows rust-orange.
import os
exec(open(os.path.join(ROOT, "jobs/2026-12-12-a/shots/warmkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.0)
packet_inside(n_iron=520, seed=12, area=(-4.0, 4.0, -3.0, 5.0), rust_wave=(0.0, DUR - 1.0), dur=DUR, wall=False)
cam, tgt = camera((0.0, -0.4, 0.5), (0.0, 0.6, 0.1), lens=30, fstop=4.0)
key(cam, 0, loc=(0.1, 0.1, 0.45)); key(cam, DUR, loc=(0.4, -4.5, 5.2), ease="EASE_IN_OUT")
key(tgt, 0, loc=(0.1, 0.8, 0.1)); key(tgt, DUR, loc=(0.0, 1.5, 0.0))
