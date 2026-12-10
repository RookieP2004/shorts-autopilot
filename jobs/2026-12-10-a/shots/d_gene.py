# The gene twist: a side glide along the fibres; the pale fast fibres' bands glow gold (alpha-actinin-3 sits in those bands).
import os
exec(open(os.path.join(ROOT, "jobs/2026-12-10-a/shots/trackkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.35, exposure=0.1)
fibre_bundle(n=30, length=30.0, seed=9, red_share=0.35, gold=True, sheath_on=False)
cam, tgt = camera((5.5, 3.0, 2.2), (0.0, 9.0, 0.0), lens=30, fstop=3.2)
key(cam, 0, loc=(5.8, 2.0, 2.4)); key(cam, DUR, loc=(3.6, 9.0, 0.9))
key(tgt, 0, loc=(0.0, 9.0, 0.0)); key(tgt, DUR, loc=(0.0, 15.0, 0.0))
