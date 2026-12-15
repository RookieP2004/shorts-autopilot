# Hook: the solar system in early January. Camera glides from a high view of Earth's (nearly circular) orbit down to
# Earth at its closest point to the Sun; Earth spins, its axis leaning away from the Sun (northern winter).
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-15-a/shots/seasonkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.5, exposure=0.2)
space(sun_loc=(0, 0, 0), sun_r=1.7)
orbit_ring((0, 0, 0), 7.0, 7.0)
root, e = earth((7.0, 0, 0), r=0.9)
key(e, 0, rot=(0, 0, 0), ease="LINEAR"); key(e, DUR, rot=(0, 0, 70), ease="LINEAR")
sunbeam(0.0, 4.0)
cam, tgt = camera((3.0, -12.0, 9.0), (3.5, 0, 0), lens=28, fstop=0)
key(cam, 0, loc=(2.0, -13.0, 9.5)); key(cam, DUR, loc=(8.6, -5.6, 1.7))
key(tgt, 0, loc=(3.0, 0, 0)); key(tgt, DUR, loc=(5.6, 0, 0.2))
