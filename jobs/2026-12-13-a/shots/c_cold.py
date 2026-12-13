# "Swipe it away and next time it starts from scratch": an app block rides the conveyor out of the dark STORAGE
# warehouse into the processor, whose core heats from blue to orange (illustrative: more work, more energy).
import os
exec(open(os.path.join(ROOT, "jobs/2026-12-13-a/shots/courtkit.py")).read())
reset(W, H, FPS, DUR, samples=SAMPLES, bloom=0.45, exposure=0.0)
core = storage_and_cpu(DUR)
blk = app_block("chat", (0, 11.0, 0.62), size=0.55, face_rot=180, name="hauled")
T = DUR
key(blk, 0, loc=(0, 10.0, 0.62), rot=(0, 0, 160), ease="LINEAR")
key(blk, T * 0.5, loc=(0, 1.4, 0.62), rot=(0, 0, 180), ease="LINEAR")
key(blk, T * 0.6, loc=(0, 0.3, 1.0), rot=(0, 0, 180))
key(blk, T * 0.7, loc=(0, -0.4, 0.58), rot=(0, 0, 180), ease="EASE_IN")
bsdf = core.node_tree.nodes.get("Principled BSDF")
es, ec = bsdf.inputs["Emission Strength"], bsdf.inputs["Emission Color"]
for t, st, col in ((0, 1.0, (0.25, 0.65, 1.0)), (T * 0.68, 1.2, (0.25, 0.65, 1.0)), (T * 0.82, 9.0, (1.0, 0.35, 0.05)),
                   (T, 14.0, (1.0, 0.28, 0.04))):
    f = int(round(t * FPS)) + 1
    es.default_value = st; es.keyframe_insert("default_value", frame=f)
    ec.default_value = (*col, 1); ec.keyframe_insert("default_value", frame=f)
heat = bpy.data.lights.new("heat", "POINT"); heat.color = (1.0, 0.4, 0.1); heat.shadow_soft_size = 1.0
ho = bpy.data.objects.new("heat", heat); bpy.context.scene.collection.objects.link(ho); ho.location = (0, -0.4, 1.2)
for t, e in ((0, 0.0), (T * 0.7, 0.0), (T * 0.88, 1800.0)):
    heat.energy = e; heat.keyframe_insert("energy", frame=int(round(t * FPS)) + 1)
for k in range(5):
    area_light((0, 1.5 + k * 2.6, 3.0), (0, 1.5 + k * 2.6, 0), 300, 2.0, "#cfe0ff", f"conv{k}")
cam, tgt = camera((1.0, 3.8, 1.5), (0, 12.0, 1.4), lens=22, fstop=5.6)
key(cam, 0, loc=(1.0, 3.8, 1.5)); key(cam, T * 0.5, loc=(1.6, 1.2, 1.7)); key(cam, T, loc=(1.9, -2.2, 2.3))
key(tgt, 0, loc=(0, 12.0, 1.4)); key(tgt, T * 0.5, loc=(0, 1.8, 0.6)); key(tgt, T, loc=(0, -0.4, 0.4))
