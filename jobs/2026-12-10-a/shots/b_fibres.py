# Inside the leg: the cut end of a muscle bundle, red (slow twitch) and pale (fast twitch) fibres side by side; the camera
# pushes in and drifts across the cross-section.
import os
exec(open(os.path.join(ROOT, "jobs/2026-12-10-a/shots/trackkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.25, exposure=0.1)
fibre_bundle(n=36, length=34.0, seed=4, red_share=0.5)
cam, tgt = camera((0.8, -8.0, 1.2), (0.0, 0.0, 0.0), lens=24, fstop=4.0)
key(cam, 0, loc=(0.9, -8.5, 1.3)); key(cam, DUR, loc=(-0.6, -2.6, 0.5))
key(tgt, 0, loc=(0.0, 0.0, 0.0)); key(tgt, DUR, loc=(0.3, 3.0, 0.1))
