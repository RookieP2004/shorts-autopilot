# The tunnel snaps shut: a wormhole drawn as glowing rings in a navy starfield; a ball of light races in from one mouth
# while the throat pinches closed before it can get through (illustration).
import os, math, random
exec(open(os.path.join(ROOT, "jobs/2026-12-18-a/shots/portalkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=0.0)
world_color("#2b4c8e", 1.0)
starfield(450, R=24)
rings = wormhole(n=24, span=4.4, r0=0.5, a=0.45, lines=False)
axis = empty((0, 0, 0), "axis")
for t, z, r in rings:
    t.parent = axis
    pinch = max(0.0, 1.0 - abs(z) / 1.3)                        # the middle rings close the most
    if pinch > 0:
        s = max(0.04, 1.0 - pinch * 0.97)
        key(t, 0, scale=(1, 1, 1)); key(t, 1.1, scale=(1, 1, 1))
        key(t, 2.3, scale=(s, s, 1)); key(t, DUR, scale=(s * 0.9, s * 0.9, 1))
ball = sphere(0.2, (0, 0, 2.6), material=M("lightball", "#fff3c8", emit="#fff1b0", emit_strength=12), seg=24)
ball.visible_shadow = False
key(ball, 0, loc=(0, 0, 2.7)); key(ball, 2.4, loc=(0, 0, 1.05), ease="LINEAR")
key(ball, 2.9, loc=(0, 0, 0.85), scale=(1, 1, 1)); key(ball, 3.6, loc=(0, 0, 1.15), scale=(0.5, 0.5, 0.5))
cam, tgt = camera((-2.0, -7.2, 1.4), (0, 0, 0.2), lens=30, fstop=0)
key(cam, 0, loc=(-2.4, -7.4, 1.8)); key(cam, DUR, loc=(1.2, -6.2, 0.9))
key(tgt, 0, loc=(0, 0, 0.5)); key(tgt, DUR, loc=(0, 0, 0.3))
