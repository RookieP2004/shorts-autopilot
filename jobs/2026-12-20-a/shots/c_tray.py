# The ice cube tray: a thin stream of water pours into the first cell; it fills to the low inner wall and spills over
# into the next, and the next, along the tray, while the camera slowly orbits.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-20-a/shots/shipkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.3, exposure=-0.2)
tr, jug = canteen()
ch = tr["cellh"]
for i, o in enumerate(tr["water"]):
    t0 = 0.15 + i * 0.32
    lv = ch * 0.98
    key(o, 0, scale=(1, 1, 0.0001), loc=(o.location.x, o.location.y, 0.004), ease="LINEAR")
    key(o, t0, scale=(1, 1, 0.0001), loc=(o.location.x, o.location.y, 0.004), ease="LINEAR")
    key(o, t0 + 0.34, scale=(1, 1, lv), loc=(o.location.x, o.location.y, lv / 2 + 0.004), ease="EASE_OUT")
    s = tr["spill"][i]
    if i < len(tr["water"]) - 1:
        key(s, 0, scale=(0.0001, 0.0001, 0.0001), ease="LINEAR")
        key(s, t0 + 0.26, scale=(0.0001, 0.0001, 0.0001), ease="LINEAR")
        key(s, t0 + 0.36, scale=(1, 1, 1), ease="EASE_OUT")
        key(s, t0 + 0.7, scale=(1, 1, 1), ease="LINEAR")
        key(s, t0 + 0.9, scale=(0.0001, 0.0001, 0.0001), ease="EASE_IN")
# the pouring stream into cell 0 (from above the frame)
x0 = tr["root"].location.x - 3 * 0.038
y0 = tr["root"].location.y - 0.019
st = cylinder(0.0035, 0.5, (x0, y0, 0.925 + 0.27), material=M("stream", "#8ad0ff", alpha=0.75, emit="#6ac0ff", emit_strength=0.6, rough=0.05), verts=12)
cam, tgt = camera((-0.3, 1.3, 1.22), (-0.1, 1.62, 0.935), lens=50, fstop=9.0)
key(cam, 0, loc=(-0.3, 1.3, 1.22)); key(cam, DUR, loc=(0.08, 1.28, 1.2))
key(tgt, 0, loc=(-0.14, 1.62, 0.935)); key(tgt, DUR, loc=(-0.04, 1.62, 0.935))
