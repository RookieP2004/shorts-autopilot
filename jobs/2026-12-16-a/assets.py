# 2026-12-16-a: "Are you still you? The Ship of Theseus" (deep-question told as a story; Tour-guide Ved at the harbour).
# Built from the November reference build jobs/2026-11-29-a (a dressed seaside set with wide / medium / low plates +
# Blender cut-outs). Set: a sunny ancient-Greek harbour, stone pier, the hero galley (patchwork of old grey and new honey
# planks) moored on the right, a SHIP TOURS board, temple on the hill. Plates: hb_wide, hb_med (hull close), hb_low
# (low hero under the bow), hb_two (Hobbes's rebuilt grey galley on the left too). Cut-outs: old_plank, new_plank, brain.
import math, os
exec(open(os.path.join(ROOT, "jobs/2026-12-16-a/shots/shipkit.py")).read())

ONLY = os.environ.get("BK_ONLY", "")


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


def want(n):
    return not ONLY or n in ONLY.split(",")


if any(want(n) for n in ("hb_wide", "hb_med", "hb_low")):
    reset(1080, 1920, 30, 0.1, samples=28, bloom=0.2, exposure=0.05)
    harbour(ship_a=True, ship_b=False, new_frac=0.55)
    if want("hb_wide"):
        camera((-0.3, -6.2, 1.7), (1.3, 6.0, 1.7), lens=22, fstop=8.0)
        still("plate_hb_wide", 1080, 1920, 28)
    if want("hb_med"):
        drop_cams(); camera((0.2, -0.6, 1.45), (4.2, 4.6, 0.9), lens=24, fstop=5.0)
        hid = [o for o in bpy.data.objects if o.name.startswith("sign")]
        for o in hid:
            o.hide_render = True                          # its words would be cut by the frame edge (lesson 12-10)
        pb = bpy.data.materials["sea"].node_tree.nodes.get("Principled BSDF")
        pb.inputs["Coat Weight"].default_value = 0.0      # no silver glare band on the horizon at this angle
        pb.inputs["Roughness"].default_value = 0.45
        still("plate_hb_med", 1080, 1920, 28)
        for o in hid:
            o.hide_render = False
        pb.inputs["Coat Weight"].default_value = 0.3
        pb.inputs["Roughness"].default_value = 0.25
    if want("hb_low"):
        drop_cams(); cam, _ = camera((0.9, 1.6, 0.35), (3.6, 9.5, 3.2), lens=19, fstop=6.0)
        dutch(cam, 3)
        still("plate_hb_low", 1080, 1920, 28)

if want("hb_two"):
    reset(1080, 1920, 30, 0.1, samples=28, bloom=0.2, exposure=0.05)
    harbour(ship_a=True, ship_b=True, new_frac=1.0, b_new=0.0)
    camera((0.0, -7.8, 2.3), (0.0, 6.0, 1.6), lens=20, fstop=8.0)
    still("plate_hb_two", 1080, 1920, 28)

if want("cutouts"):
    reset(800, 800, samples=36, transparent=True, bloom=0.2)
    world_hdri("studio", 0.6, backdrop=None)
    area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
    area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#d0e8ff", "r")
    p = box((0.12, 1.6, 0.3), (0, 0, 0.3), (0, 0, 0), material=old_wood(), bevel=0.02, name="oldp")
    sprite_camera((0, 0, 0.3), dist=2.6, height=0.9, lens=50, azimuth=-60)
    still("old_plank", 800, 800, 36, transparent=True, crop=True)
    bpy.data.objects.remove(p)
    p = box((0.12, 1.6, 0.3), (0, 0, 0.3), (0, 0, 0), material=new_wood(), bevel=0.02, name="newp")
    still("new_plank", 800, 800, 36, transparent=True, crop=True)
    bpy.data.objects.remove(p)
    drop_cams()
    brain((0, 0, 0.5), 0.5)
    sprite_camera((0, 0, 0.5), dist=2.6, height=1.3, lens=50, azimuth=-75)
    still("brain", 800, 800, 36, transparent=True, crop=True)
