# Hook: a low glide over the iron grains inside a hand warmer; a wave of rust sweeps toward the camera and the warm
# glow rises (illustrative: real grains are microscopic and don't glow).
import os
exec(open(os.path.join(ROOT, "jobs/2026-12-12-a/shots/warmkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.0)
packet_inside(n_iron=240, seed=3, area=(-2.6, 2.6, -1.0, 5.0), rust_wave=(-1.0, DUR - 0.8), dur=DUR)
cam, tgt = camera((0.2, -2.2, 1.1), (0.0, 3.0, 0.3), lens=24, fstop=3.2)
key(cam, 0, loc=(0.5, -2.2, 2.4)); key(cam, DUR, loc=(-0.2, 0.0, 0.9))
key(tgt, 0, loc=(0.2, 1.6, 0.0)); key(tgt, DUR, loc=(-0.4, 2.2, 0.05))
