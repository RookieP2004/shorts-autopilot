# Inside the eye (illustrative): winter's blue mirror. A ray comes in, hits the tightly packed blue fibres and scatters
# into many short rays that zigzag through the rods, which light up one by one: more light gets caught.
import os, math, random
exec(open(os.path.join(ROOT, "jobs/2026-12-29-a/shots/herdkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.45, exposure=0.1)
fibres, rods = eye_inside("winter", spacing=0.22)
a = ray((0.8, -3.0, 4.2), (0.2, 3.7, 2.3), "#e8f0ff", r=0.07, name="in")
key(a, 0, scale=(1, 1, 0.001)); key(a, DUR * 0.3, scale=(1, 1, 1.0), ease="LINEAR")
rnd = random.Random(4)
for i in range(9):
    end = (0.2 + rnd.uniform(-2.6, 2.6), rnd.uniform(0.4, 2.6), rnd.uniform(0.6, 4.0))
    r = ray((0.2, 3.7, 2.3), end, "#7fb8ff", r=0.04, strength=14.0, name=f"sc{i}")
    t0 = DUR * (0.32 + 0.05 * i)
    key(r, 0, scale=(1, 1, 0.001)); key(r, t0, scale=(1, 1, 0.001)); key(r, t0 + 0.4, scale=(1, 1, 1.0), ease="LINEAR")
glow = bpy.data.materials.get("rod")
p = glow.node_tree.nodes.get("Principled BSDF")
for t, s in ((0.0, 0.35), (DUR * 0.35, 0.35), (DUR, 2.2)):
    p.inputs["Emission Strength"].default_value = s
    p.inputs["Emission Strength"].keyframe_insert("default_value", frame=int(round(t * FPS)) + 1)
cam, tgt = camera((-2.4, -2.6, 2.8), (0.2, 3.0, 2.3), lens=24, fstop=6.0)
key(cam, 0, loc=(-2.4, -2.6, 2.8)); key(cam, DUR, loc=(-1.2, -0.4, 2.5))
key(tgt, 0, loc=(0.2, 3.0, 2.3)); key(tgt, DUR, loc=(0.2, 3.2, 2.2))
