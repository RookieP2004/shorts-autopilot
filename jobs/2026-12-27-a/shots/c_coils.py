# Behind the cutaway fridge: the compressor squeezes the gas and the camera rises along the back while hot orange
# refrigerant races through the zig-zag condenser and heat shimmers off it into the room. Illustrative.
import os, math
exec(open(os.path.join(ROOT, "jobs/2026-12-27-a/shots/dinerkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.9, exposure=-0.2, motion_blur=False)
cutaway(hot=3.2)
for o in bpy.data.objects:                            # let the coils carry the light: dark panel, no fill glow on it
    if o.name == "heat":
        o.data.energy *= 0.06
bpy.data.objects["cond"].data.materials[0] = M("whitehot", "#ffd8b0", emit="#ff8a40", emit_strength=10)
bpy.data.objects["back"].data.materials[0] = M("cbackdark", "#2a2f3a", rough=0.5, metal=0.2)
evap, comp, cond = loop_points()
hotd = M("hotd", "#ffd0a0", emit="#ff6a20", emit_strength=8)
N = 22
for k in range(N):
    d = sphere(0.04, along(cond, k / N), material=hotd, seg=12)
    for j in range(13):
        t = DUR * j / 12
        key(d, t, loc=along(cond, (k / N + 0.2 * t / DUR) % 1.0), ease="LINEAR")
comp_o = [o for o in bpy.data.objects if o.name.startswith("compressor")][0]
for j in range(9):
    key(comp_o, DUR * j / 8, scale=(1.0, 1.0, 1.0 if j % 2 == 0 else 1.06))
cam, tgt = camera((2.2, 2.6, 0.6), (0.0, 0.85, 0.7), lens=26, fstop=5.0)
key(cam, 0, loc=(2.0, 2.7, 0.5)); key(cam, DUR, loc=(1.1, 3.0, 2.0))
key(tgt, 0, loc=(-0.1, 0.9, 0.5)); key(tgt, DUR, loc=(0.0, 0.8, 1.7))
