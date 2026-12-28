# Shared builder for 2026-12-28-a ("Walking through a door makes you forget"): the house (the Christmas living room from
# 2026-12-25-a, with a real doorway cut into its back wall onto a bright tiled kitchen: counters, drawers, a fridge, upper
# cabinets, a window) and inventor Ved's workshop (concrete floor, pegboard with tools, a workbench with blueprints, a
# whiteboard, and his test rig: a free-standing door frame with a real door between two little tables carrying boxes).
# Every design is our own original art. Exec'd by the shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD

_keep = {k: globals()[k] for k in ("W", "H", "FPS", "DUR", "SAMPLES") if k in globals()}
exec(compile(open(os.path.join(ROOT, "jobs/2026-12-25-a/shots/sofakit.py")).read(), "sofakit", "exec"), globals())
globals().update(_keep)

_KDIR = os.path.join(ROOT, "jobs/2026-12-28-a/assets")
DOOR_X = -0.95          # centre of the living-room doorway (back wall, y 3.0)
DOOR_W = 0.96
DOOR_H = 2.12


def _tex2(name, size, draw, bg=(20, 24, 40)):
    p = os.path.join(_KDIR, f"tex_{name}.png")
    if os.path.exists(p):
        return p
    os.makedirs(_KDIR, exist_ok=True)
    im = _PI.new("RGB", size, bg)
    draw(im, _PD.Draw(im))
    im.save(p)
    return p


def blueprint_tex():
    def d_(im, d):
        W_, H_ = im.size
        for x in range(0, W_, 24):
            d.line([(x, 0), (x, H_)], fill=(52, 92, 160))
        for y in range(0, H_, 24):
            d.line([(0, y), (W_, y)], fill=(52, 92, 160))
        c = (226, 238, 255)
        d.rectangle([120, 70, 260, 380], outline=c, width=5)          # a door frame, front view
        d.rectangle([140, 90, 240, 380], outline=c, width=3)
        d.ellipse([222, 230, 234, 242], outline=c, width=3)
        d.line([(60, 400), (460, 400)], fill=c, width=3)
        for x in (60, 460):
            d.line([(x, 390), (x, 410)], fill=c, width=3)
        d.rectangle([300, 120, 450, 300], outline=c, width=3)        # the box on a table
        d.line([(300, 120), (330, 95), (480, 95), (450, 120)], fill=c, width=3)
        d.line([(480, 95), (480, 270), (450, 300)], fill=c, width=3)
        d.rectangle([40, 30, 200, 52], outline=c, width=2)
    return _tex2("blueprint", (512, 448), d_, bg=(28, 62, 128))


def board_tex():
    def d_(im, d):
        W_, H_ = im.size
        blue, red, grn = (40, 80, 170), (200, 60, 50), (40, 140, 80)
        d.rectangle([40, 60, 150, 200], outline=blue, width=6)         # room A
        d.rectangle([330, 60, 440, 200], outline=blue, width=6)        # room B
        d.line([(150, 130), (330, 130)], fill=red, width=6)
        d.polygon([(330, 130), (305, 115), (305, 145)], fill=red)
        d.rectangle([228, 90, 252, 170], outline=grn, width=5)         # the door between
        for k in range(3):
            d.line([(60, 250 + k * 34), (60 + 180 + k * 40, 250 + k * 34)], fill=(70, 70, 80), width=5)
    return _tex2("board", (480, 360), d_, bg=(246, 246, 242))


def tile_tex():
    def d_(im, d):
        W_, H_ = im.size
        s = W_ // 8
        for i in range(8):
            for j in range(8):
                c = (244, 236, 220) if (i + j) % 2 == 0 else (196, 112, 82)
                d.rectangle([i * s, j * s, i * s + s - 2, j * s + s - 2], fill=c)
    return _tex2("tile", (512, 512), d_, bg=(200, 200, 200))


def kitchen():
    """A bright kitchen behind the living room's back wall: x -3.2..-0.15, y 3.16..7.0, ceiling 3.0. Fridge at (-2.6, 6.55),
    counter run along y 6.7 from x -1.9 to 1.0 with the cutlery drawer at (-0.95, 6.4, 0.78); window over the sink at x 0.2."""
    tm = M("ktile", "#ffffff", rough=0.35, image=tile_tex())
    fl = plane(3.3, 3.9, (-1.68, 5.08, 0.001), material=tm, name="kfloor")
    me = fl.data
    uv = me.uv_layers.active
    if uv:
        for d in uv.data:
            d.uv = (d.uv[0] * 2.3, d.uv[1] * 2.6)
    kw = M("kwall", "#f0e2c6", rough=0.85)
    box((3.4, 0.16, 3.0), (-1.68, 7.08, 1.5), material=kw, bevel=0.0, name="k_back")
    box((0.16, 4.1, 3.0), (-3.28, 5.05, 1.5), material=kw, bevel=0.0, name="k_left")
    box((0.16, 4.1, 3.0), (-0.08, 5.05, 1.5), material=kw, bevel=0.0, name="k_right")
    box((3.4, 4.1, 0.14), (-1.68, 5.05, 3.07), material=M("kceil", "#f7f7f3", rough=0.9), bevel=0.0, name="k_ceil")
    # window over the sink, onto the snowy garden
    g = box((0.9, 0.3, 0.9), (-0.85, 7.08, 1.75), material=M("kwin", "#d8ecfb", rough=0.05, transmission=1.0, alpha=0.06), bevel=0.0, name="k_win")
    md = bpy.data.objects["k_back"].modifiers.new("hole", "BOOLEAN"); md.object = g; md.operation = "DIFFERENCE"
    fr = M("frame", "#f6efe2", rough=0.4)
    for (sx, sz, w, h) in ((-0.85, 2.22, 1.0, 0.07), (-0.85, 1.28, 1.0, 0.07), (-1.32, 1.75, 0.07, 1.0), (-0.38, 1.75, 0.07, 1.0)):
        box((w, 0.2, h), (sx, 7.0, sz), material=fr, bevel=0.01)
    # base cabinets + worktop
    cab = M("kcab", "#f2c14e", rough=0.45, coat=0.3)
    top = M("ktop", "#3a3f47", rough=0.25, coat=0.5)
    box((2.0, 0.62, 0.86), (-1.27, 6.7, 0.43), material=cab, bevel=0.02, name="kbase")
    box((2.06, 0.68, 0.05), (-1.27, 6.68, 0.885), material=top, bevel=0.01, name="ktopb")
    knob = M("knob", "#3a3f47", metal=0.8, rough=0.3)
    for k in range(3):
        x = -1.95 + k * 0.66
        box((0.6, 0.02, 0.005), (x, 6.385, 0.62), material=M("kseam", "#c99a2e", rough=0.6), bevel=0.0)
        cylinder(0.018, 0.04, (x, 6.37, 0.5), (90, 0, 0), knob, verts=12)
    # the cutlery drawer, pulled half open, with spoons
    box((0.56, 0.4, 0.16), (-1.3, 6.32, 0.78), material=cab, bevel=0.01, name="drawer")
    box((0.5, 0.34, 0.02), (-1.3, 6.32, 0.85), material=M("drin", "#fbf3e0", rough=0.7), bevel=0.0)
    st = M("spoon", "#d9dee4", metal=0.9, rough=0.18)
    for k in range(5):
        box((0.03, 0.26, 0.012), (-1.47 + k * 0.08, 6.3, 0.865), material=st, bevel=0.004)
        sphere(0.03, (-1.47 + k * 0.08, 6.18, 0.868), scale=(1, 1.4, 0.3), material=st, seg=12)
    # sink, tap, kettle, fruit bowl
    box((0.5, 0.42, 0.04), (-0.75, 6.68, 0.9), material=M("sink", "#c9cfd6", metal=0.8, rough=0.25), bevel=0.01)
    seg((-0.75, 6.9, 0.9), (-0.75, 6.9, 1.2), 0.02, M("tap", "#d9dee4", metal=0.9, rough=0.2))
    seg((-0.75, 6.9, 1.2), (-0.75, 6.72, 1.2), 0.02, M("tap", "#d9dee4", metal=0.9, rough=0.2))
    cylinder(0.11, 0.22, (-0.42, 6.72, 1.02), material=M("kettle", "#d23a34", rough=0.25, coat=0.6), verts=32)
    cylinder(0.16, 0.08, (-2.0, 6.7, 0.95), material=M("bowl", "#f6efe2", rough=0.3, coat=0.4), verts=32)
    for k, c in enumerate(("#e0a32a", "#b3121b", "#7aa83a")):
        sphere(0.06, (-2.06 + k * 0.07, 6.68 + 0.03 * (k % 2), 1.02), material=M("fruit" + c, c, rough=0.4), seg=16)
    # upper cabinet left of the window, a clock and a tea towel
    up = M("kup", "#2f6a8a", rough=0.5, coat=0.2)
    box((0.85, 0.36, 0.7), (-1.88, 6.86, 2.15), material=up, bevel=0.02)
    box((0.02, 0.36, 0.5), (-1.88, 6.675, 2.15), material=M("kupseam", "#24536c"), bevel=0.0)
    cylinder(0.16, 0.04, (-2.75, 7.0, 2.45), (90, 0, 0), M("clock", "#f6efe2", rough=0.4), verts=32)
    torus(0.16, 0.02, (-2.75, 6.98, 2.45), (90, 0, 0), M("clockrim", "#d23a34", rough=0.4))
    box((0.2, 0.01, 0.3), (-1.0, 6.37, 0.6), material=M("towel", "#d23a34", rough=0.9, noise_bump=0.3), bevel=0.0)
    # the fridge (tall, white, two doors) with magnets
    fw = M("fridge", "#f4f6f8", rough=0.3, coat=0.4)
    box((0.8, 0.7, 1.9), (-2.75, 6.62, 0.95), material=fw, bevel=0.04, name="fridge")
    box((0.78, 0.02, 0.01), (-2.75, 6.265, 1.25), material=M("fseam", "#c9cfd6", rough=0.4), bevel=0.0)
    for z in (0.9, 1.55):
        box((0.03, 0.04, 0.32), (-2.45, 6.24, z), material=M("fhandle", "#c9cfd6", metal=0.8, rough=0.25), bevel=0.01)
    for k, c in enumerate(("#d23a34", "#3f7fbf", "#2f8a52", "#f2b04a")):
        box((0.08, 0.02, 0.06), (-2.95 + (k % 2) * 0.18, 6.26, 1.55 + (k // 2) * 0.14), material=M("mag" + c, c, rough=0.5), bevel=0.01)
    box((0.22, 0.01, 0.28), (-2.8, 6.262, 1.15), material=M("note", "#fff6c9", rough=0.8), bevel=0.0)
    # pendant lamps and bright light, so the doorway glows from the living room
    for x in (-2.1, -1.0):
        seg((x, 5.0, 3.0), (x, 5.0, 2.45), 0.008, M("cord", "#222222"))
        cone(0.18, 0.18, (x, 5.0, 2.4), material=M("shade", "#2f6a8a", rough=0.4), )
        sphere(0.06, (x, 5.0, 2.32), material=M("kbulb", "#fff2cc", emit="#ffe9b0", emit_strength=20), seg=12)
    area_light((-1.6, 4.6, 2.9), (-1.6, 5.6, 0.0), 420, 2.4, "#fff1da", "k_top")
    area_light((-0.85, 7.6, 1.8), (-1.6, 4.5, 1.0), 260, 1.2, "#dfeeff", "k_window")
    area_light((-1.6, 3.6, 1.6), (-1.6, 6.6, 1.0), 120, 2.0, "#ffe2c2", "k_fill")


def doorway_cut(door_angle=78):
    """Cut the doorway into the living room's back wall (drop the left picture), trim it, hang an open door."""
    for o in list(bpy.data.objects):
        if o.type == "MESH" and -1.7 < o.location.x < -0.3 and 2.85 < o.location.y < 3.0 and o.location.z > 1.4:
            bpy.data.objects.remove(o)                                     # the old picture and its frame
    g = box((DOOR_W, 0.5, DOOR_H), (DOOR_X, 3.08, DOOR_H / 2), material=M("dhole", "#ffffff"), bevel=0.0, name="door_hole")
    for wall in ("back_wall", "skirt"):
        ob = bpy.data.objects.get(wall)
        if ob:
            md = ob.modifiers.new("door", "BOOLEAN"); md.object = g; md.operation = "DIFFERENCE"
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.startswith("Cube") and abs(ob.location.y - 2.98) < 0.02 and ob.location.z < 0.1:
            md = ob.modifiers.new("door", "BOOLEAN"); md.object = g; md.operation = "DIFFERENCE"
    g.hide_render = True; g.hide_viewport = True
    trim = M("dtrim", "#f6efe2", rough=0.4)
    for (sx, sz, w, h) in ((DOOR_X - DOOR_W / 2 - 0.05, DOOR_H / 2, 0.1, DOOR_H + 0.05),
                           (DOOR_X + DOOR_W / 2 + 0.05, DOOR_H / 2, 0.1, DOOR_H + 0.05),
                           (DOOR_X, DOOR_H + 0.05, DOOR_W + 0.2, 0.1)):
        box((w, 0.24, h), (sx, 3.06, sz), material=trim, bevel=0.01)
    return hang_door((DOOR_X + DOOR_W / 2, 3.14, 0), DOOR_W - 0.04, DOOR_H - 0.03, door_angle, "hdoor", "#2f6a8a")


def hang_door(hinge, w, h, angle, name, col):
    """A panel door hinged at `hinge` (its right edge, seen from -y). angle 0 = closed in the doorway plane, + = swung
    away into +y. Returns the hinge pivot (key its rotation z to swing it)."""
    piv = bpy.data.objects.new(name + "_pivot", None); bpy.context.scene.collection.objects.link(piv)
    piv.location = hinge
    dm = M("door_" + name, col, rough=0.45, coat=0.3)
    leaf = box((w, 0.045, h), (-w / 2, 0, h / 2), material=dm, bevel=0.01, name=name)
    leaf.parent = piv; leaf.location = (-w / 2, 0.0, h / 2)
    pm = M("dpanel" + name, col, rough=0.55)
    for (zc, ph) in ((h * 0.72, h * 0.36), (h * 0.27, h * 0.36)):
        for side in (-1, 1):
            p = box((w * 0.68, 0.012, ph), (0, 0, 0), material=pm, bevel=0.01)
            p.parent = leaf; p.location = (0, side * 0.026, zc - h / 2)
    kb = M("dknob", "#d9a441", metal=0.9, rough=0.25)
    for side in (-1, 1):
        s = sphere(0.035, (0, 0, 0), material=kb, seg=16)
        s.parent = leaf; s.location = (-w / 2 + 0.09, side * 0.06, 0.98 - h / 2)
    piv.rotation_euler = (0, 0, math.radians(-angle))
    return piv


def home_set(door_angle=78, hdri=0.3):
    piv, earth = living_room(hdri)
    kitchen()
    return doorway_cut(door_angle)


# ------------------------------------------------------------------ inventor Ved's workshop
def pegboard(y, x0, x1):
    pb = M("peg", "#c8a77a", rough=0.85)
    box((x1 - x0, 0.04, 1.3), ((x0 + x1) / 2, y, 1.75), material=pb, bevel=0.0, name="pegboard")
    dot = M("pegdot", "#6a5236", rough=0.9)
    for i in range(int((x1 - x0) / 0.12)):
        for j in range(10):
            if (i + j) % 2 == 0:
                cylinder(0.01, 0.01, (x0 + 0.06 + i * 0.12, y - 0.022, 1.15 + j * 0.12), (90, 0, 0), dot, verts=6, bevel=0.0)
    tool = M("tool", "#d23a34", rough=0.4, coat=0.4)
    steel_ = M("tsteel", "#c9cfd6", metal=0.85, rough=0.25)
    # a hammer, a saw, wrenches, a coil of cable
    box((0.04, 0.03, 0.34), (x0 + 0.4, y - 0.05, 1.8), material=M("handle", "#a8703f", rough=0.6), bevel=0.01)
    box((0.16, 0.05, 0.06), (x0 + 0.4, y - 0.05, 1.98), material=steel_, bevel=0.01)
    box((0.5, 0.01, 0.16), (x0 + 1.0, y - 0.04, 2.0), (0, 8, 0), material=steel_, bevel=0.0)
    box((0.12, 0.04, 0.1), (x0 + 0.72, y - 0.05, 2.02), material=tool, bevel=0.02)
    for k in range(4):
        box((0.03, 0.02, 0.2 + k * 0.05), (x0 + 1.5 + k * 0.1, y - 0.04, 1.6), material=steel_, bevel=0.005)
    torus(0.14, 0.03, (x0 + 2.1, y - 0.06, 1.75), (90, 0, 0), M("cable", "#2f8a52", rough=0.5))
    box((0.3, 0.12, 0.22), (x0 + 2.6, y - 0.08, 1.4), material=tool, bevel=0.03)


def test_table(x, y, col):
    tw = wood("#b07a48", "#8a5a3c", "ttable", 4.0)
    box((0.8, 0.6, 0.05), (x, y, 0.74), material=tw, bevel=0.02)
    for sx in (-0.34, 0.34):
        for sy in (-0.24, 0.24):
            cylinder(0.025, 0.72, (x + sx, y + sy, 0.36), material=M("tleg", "#3a3f47", metal=0.6, rough=0.4), verts=10)
    b = box((0.3, 0.3, 0.26), (x, y, 0.9), material=M("tbox" + col, col, rough=0.5), bevel=0.02, name="box_" + col)
    box((0.31, 0.06, 0.265), (x, y, 0.9), material=M("ribbonbox", "#f6efe2", rough=0.6), bevel=0.01)
    return b


def workshop(door_angle=70, hdri=0.35):
    """Room x -3.6..3.6, y -6..3.2 (back wall y 3.2), ceiling 3.3. Workbench along the left wall at x -3.05, y 0.2..2.4.
    Whiteboard on the right wall (x 3.5, y 0.9). Test rig: free-standing door frame at (0.2, 1.0) facing -y (door
    hinged on its right post, swung open), start table (-1.5, 1.0) with a red box, end table (1.9, 1.0) with a blue box."""
    world_hdri("studio", hdri, backdrop=(0.82, 0.8, 0.76))
    cm = M("concrete", "#9aa0a4", rough=0.8, noise_bump=0.35)
    plane(7.4, 10.0, (0, -1.4, 0), material=cm, name="wfloor")
    box((2.2, 2.2, 0.004), (0.2, 1.0, 0.003), material=M("mat", "#2f6f5a", rough=0.95), bevel=0.0)
    wl = M("wwall", "#cfd8dc", rough=0.85)
    box((7.4, 0.16, 3.3), (0, 3.28, 1.65), material=M("wback", "#e8ddc8", rough=0.85), bevel=0.0, name="w_back")
    box((0.16, 10.0, 3.3), (-3.68, -1.4, 1.65), material=wl, bevel=0.0, name="w_left")
    box((0.16, 10.0, 3.3), (3.68, -1.4, 1.65), material=wl, bevel=0.0, name="w_right")
    box((7.4, 10.0, 0.14), (0, -1.4, 3.37), material=M("wceil", "#eef0ee", rough=0.9), bevel=0.0, name="w_ceil")
    # stripes on the floor: same distance either way
    tape = M("tape", "#f2c14e", rough=0.6)
    box((3.6, 0.05, 0.004), (0.2, 0.55, 0.006), material=tape, bevel=0.0)
    pegboard(3.18, -3.2, 0.2)
    # a tall window strip high on the back wall (soft daylight)
    g = box((2.4, 0.4, 0.8), (2.0, 3.28, 2.5), material=M("wwin", "#d8ecfb", rough=0.05, transmission=1.0, alpha=0.06), bevel=0.0)
    md = bpy.data.objects["w_back"].modifiers.new("hole", "BOOLEAN"); md.object = g; md.operation = "DIFFERENCE"
    g.hide_render = True
    plane(2.6, 1.0, (2.0, 3.5, 2.5), rot=(90, 0, 0), material=M("wsky", "#dff0ff", emit="#e8f4ff", emit_strength=2.2))
    for k in range(5):
        box((0.04, 0.2, 0.8), (0.9 + k * 0.55, 3.28, 2.5), material=M("wmull", "#3a3f47", metal=0.5), bevel=0.0)
    # a big blueprint poster and a shelf of paint tins on the back wall
    box((1.0, 0.03, 0.8), (2.3, 3.19, 1.45), material=M("bpframe", "#3a3f47", metal=0.4), bevel=0.01)
    plane(0.92, 0.72, (2.3, 3.17, 1.45), rot=(90, 0, 0), material=M("bprint2", "#ffffff", rough=0.6, image=blueprint_tex()))
    box((1.2, 0.3, 0.04), (0.95, 3.1, 1.95), material=wood("#a8703f", "#86552e", "shelf2", 4.0), bevel=0.01)
    for k, c in enumerate(("#d23a34", "#3f7fbf", "#f2c14e", "#2f8a52", "#f6efe2")):
        cylinder(0.08, 0.16, (0.5 + k * 0.22, 3.1, 2.05), material=M("tin" + c, c, rough=0.35, metal=0.3), verts=20)
    # workbench with blueprints, a lamp and a prototype (a small door model)
    bw = wood("#a8703f", "#86552e", "bench", 4.0, 0.55)
    box((0.9, 2.4, 0.08), (-3.1, 1.2, 0.92), material=bw, bevel=0.02)
    box((0.85, 2.3, 0.7), (-3.12, 1.2, 0.45), material=M("benchbase", "#3f5a7a", rough=0.5), bevel=0.02)
    bp = M("bprint", "#ffffff", rough=0.6, image=blueprint_tex())
    plane(0.62, 0.54, (-3.0, 0.8, 0.965), rot=(0, 0, 90 - 6), material=bp)
    plane(0.5, 0.44, (-3.05, 1.6, 0.966), rot=(0, 0, 90 + 9), material=bp)
    seg((-3.4, 2.1, 0.96), (-3.25, 2.1, 1.45), 0.015, M("lampbar", "#3a3f47", metal=0.6))
    cone(0.12, 0.16, (-3.15, 2.0, 1.45), (0, -60, 0), M("lampsh", "#d23a34", rough=0.4))
    sphere(0.04, (-3.1, 2.0, 1.4), material=M("lbulb", "#fff2cc", emit="#ffe9b0", emit_strength=15), seg=10)
    hang_door((-2.75, 1.95, 0.96), 0.18, 0.34, 40, "mini", "#2f8a52")
    # whiteboard on the right wall
    wb = M("wboard", "#ffffff", rough=0.4, image=board_tex())
    box((0.06, 1.7, 1.15), (3.58, 0.6, 1.7), material=M("wbframe", "#c9cfd6", metal=0.6, rough=0.3), bevel=0.01)
    plane(1.6, 1.08, (3.545, 0.6, 1.7), rot=(90, 0, -90), material=wb)
    # the test rig
    fr = M("rigframe", "#f6efe2", rough=0.4)
    fx, fy = 0.2, 1.0
    box((0.1, 0.14, 2.2), (fx - 0.53, fy, 1.1), material=fr, bevel=0.01)
    box((0.1, 0.14, 2.2), (fx + 0.53, fy, 1.1), material=fr, bevel=0.01)
    box((1.16, 0.14, 0.1), (fx, fy, 2.2), material=fr, bevel=0.01)
    for sx in (-0.53, 0.53):
        box((0.12, 0.5, 0.05), (fx + sx, fy, 0.025), material=M("rigfoot", "#3a3f47", metal=0.5), bevel=0.01)
    door = hang_door((fx + 0.48, fy + 0.07, 0), 0.94, 2.12, door_angle, "rigdoor", "#d23a34")
    b1 = test_table(-1.6, 1.0, "#d23a34")
    b2 = test_table(2.0, 1.0, "#3f7fbf")
    # stools, a toolbox, a parts crate
    cylinder(0.2, 0.04, (-2.2, -0.4, 0.62), material=M("stool", "#d23a34", rough=0.4), verts=24)
    cylinder(0.03, 0.6, (-2.2, -0.4, 0.3), material=M("tleg", "#3a3f47", metal=0.6, rough=0.4), verts=10)
    box((0.6, 0.4, 0.4), (2.9, 2.6, 0.2), material=M("crate", "#c8a77a", rough=0.8), bevel=0.02)
    box((0.5, 0.3, 0.3), (2.85, 2.55, 0.55), material=M("tbox2", "#f2c14e", rough=0.5), bevel=0.03)
    # hanging shop lamps + soft key
    for x in (-1.4, 1.8):
        seg((x, 0.8, 3.3), (x, 0.8, 2.75), 0.008, M("cord", "#222222"))
        cone(0.26, 0.2, (x, 0.8, 2.7), material=M("shop", "#2f8a52", rough=0.35, metal=0.3))
        sphere(0.07, (x, 0.8, 2.6), material=M("wbulb", "#fff2cc", emit="#ffe9b0", emit_strength=18), seg=12)
    area_light((-2.4, -3.0, 2.8), (0.2, 1.4, 0.9), 650, 3.6, "#ffe2c2", "w_key")
    area_light((2.8, -2.6, 2.4), (0.2, 1.4, 0.9), 220, 3.0, "#cfe0ff", "w_fill")
    area_light((0.2, 0.8, 3.15), (0.2, 0.8, 0.0), 300, 3.0, "#fff1da", "w_top")
    drop_cams()
    return door, b1, b2
