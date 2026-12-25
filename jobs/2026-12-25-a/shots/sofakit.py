# Shared builder for 2026-12-25-a ("You're doing half a million mph on your sofa"): fellow-friend Ved's Christmas living
# room (a red sofa under a snowy window with string lights, a decorated tree with presents, a fireplace with stockings,
# a bookshelf, a floor lamp, a rug, a coffee table with a brass orrery, cocoa mugs and cookies) and an airliner cabin at
# cruise (rows of seats, oval windows onto a sunny cloud sea, overhead bins, a tray table with a still glass of cola).
# Every design is our own original art. Exec'd by the shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD

# sofa(), plant(), lamp(), router() + checker_mat(), seg(), tree(), house(), sunny(), drop_cams() (frozen helpers, 11-13-b)
_src = open(os.path.join(ROOT, "jobs/2026-11-13-b/assets.py")).read().split("\ndef room_angles(")[0]
_src = _src.split("\nROUTER_AT")[0]
_keep = {k: globals()[k] for k in ("W", "H", "FPS", "DUR", "SAMPLES") if k in globals()}
exec(compile(_src, "b13_helpers", "exec"), globals())
globals().update(_keep)

_KDIR = os.path.join(ROOT, "jobs/2026-12-25-a/assets")
_M = {}


def M(name, color, **k):
    m = _M.get(name)
    try:
        if m is not None:
            m.name
            return m
    except ReferenceError:
        pass
    m = mat(name, color, **k)
    _M[name] = m
    return m


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


def _tex(name, size, draw, bg=(20, 24, 40)):
    p = os.path.join(_KDIR, f"tex_{name}.png")
    if os.path.exists(p):
        return p
    os.makedirs(_KDIR, exist_ok=True)
    im = _PI.new("RGB", size, bg)
    draw(im, _PD.Draw(im))
    im.save(p)
    return p


def pic_tex():
    def d_(im, d):
        W, H = im.size
        for y in range(H):
            t = y / H
            d.line([(0, y), (W, y)], fill=(int(250 - 60 * t), int(190 - 40 * t), int(120 + 40 * t)))
        d.ellipse([W * 0.6, H * 0.18, W * 0.8, H * 0.18 + W * 0.2], fill=(255, 236, 170))
        d.polygon([(0, H * 0.75), (W * 0.35, H * 0.45), (W * 0.7, H * 0.8), (W, H * 0.6), (W, H), (0, H)], fill=(70, 110, 120))
        d.polygon([(0, H * 0.9), (W * 0.5, H * 0.7), (W, H * 0.92), (W, H), (0, H)], fill=(40, 70, 90))
    return _tex("pic", (400, 300), d_)


def emit_image(name, path, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path)
    nt.links.new(tx.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


# ------------------------------------------------------------------ living-room props
def xmas_tree(loc=(0, 0, 0), h=2.3, seed=3, name="xtree"):
    x, y, z = loc
    rnd = random.Random(seed)
    g = M("needles", "#2f7a46", rough=0.7, noise_bump=0.5)
    cylinder(0.06, 0.4, (x, y, z + 0.2), material=M("trunk", "#5a3a22"))
    lathe([(0.0, 0), (0.3, 0.0), (0.26, 0.3), (0.0, 0.3)], loc=(x, y, z), material=M("tpot", "#c8463a", rough=0.5))
    for k in range(5):
        r = 0.85 * (1 - k * 0.18)
        cone(r, h * 0.32, (x, y, z + 0.45 + k * h * 0.15 + h * 0.16), material=g, name=f"{name}_c{k}")
    cols = ["#e2313b", "#ffcf3a", "#f4f1ea", "#3f8fe0"]
    for k in range(34):
        t = rnd.random()
        zz = z + 0.55 + t * h * 0.75
        rr = 0.8 * (1 - t * 0.9) * 0.92
        a = rnd.uniform(-2.4, 1.0) - math.pi / 2
        col = cols[k % 4]
        sphere(0.05, (x + rr * math.cos(a), y + rr * math.sin(a), zz),
               material=M("bauble" + col, col, rough=0.15, metal=0.6, coat=0.5), seg=16)
    for k in range(60):
        t = rnd.random()
        zz = z + 0.5 + t * h * 0.8
        rr = 0.82 * (1 - t * 0.9) * 0.95
        a = rnd.uniform(-2.6, 1.2) - math.pi / 2
        sphere(0.016, (x + rr * math.cos(a), y + rr * math.sin(a), zz),
               material=M("tlight", "#ffe2a0", emit="#ffd27a", emit_strength=14), seg=8)
    sphere(0.1, (x, y, z + 0.45 + h * 0.96), scale=(1, 0.4, 1), material=M("star", "#ffd25a", emit="#ffcf3a", emit_strength=8), seg=16)
    L = bpy.data.lights.new(name + "_glow", "POINT"); L.energy = 60; L.color = hexrgb("#ffcf8a"); L.shadow_soft_size = 0.6
    o = bpy.data.objects.new(name + "_glow", L); bpy.context.scene.collection.objects.link(o); o.location = (x, y - 0.9, z + 1.1)


def present(loc, size, col, ribbon, rot=0):
    x, y, z = loc
    sx, sy, sz = size
    box((sx, sy, sz), (x, y, z + sz / 2), (0, 0, rot), material=M("gift" + col, col, rough=0.45, coat=0.3), bevel=0.01)
    rm = M("rib" + ribbon, ribbon, rough=0.3, metal=0.3, coat=0.5)
    box((sx * 1.02, 0.03, sz * 1.02), (x, y, z + sz / 2), (0, 0, rot), material=rm, bevel=0.0)
    box((0.03, sy * 1.02, sz * 1.02), (x, y, z + sz / 2), (0, 0, rot), material=rm, bevel=0.0)
    sphere(0.035, (x, y, z + sz + 0.02), scale=(1.4, 1.0, 0.6), material=rm, seg=12)


def string_lights(x0, x1, y, z, sag=0.12, n=22, name="sl"):
    cols = ["#ff6b6b", "#ffd25a", "#7fe9c0", "#8fc8ff"]
    for k in range(n):
        t = k / (n - 1)
        x = x0 + (x1 - x0) * t
        zz = z - sag * 4 * t * (1 - t)
        col = cols[k % 4]
        sphere(0.028, (x, y, zz), scale=(1, 1, 1.3), material=M("bulb" + col, col, emit=col, emit_strength=10), seg=10)


def fireplace(x, y):
    """On the left wall at x, facing +x, centred at y."""
    brick = M("brick", "#b25a3c", rough=0.85, noise_bump=0.4)
    box((0.45, 1.6, 1.15), (x + 0.22, y, 0.575), material=brick, bevel=0.02)
    box((0.6, 1.8, 0.1), (x + 0.3, y, 1.2), material=M("mantel", "#f4ead8", rough=0.5), bevel=0.02)
    box((0.1, 0.9, 0.62), (x + 0.42, y, 0.38), material=M("hearth", "#1d1a1a", rough=0.9), bevel=0.01)
    fire = M("fire", "#ff8a2a", emit="#ff7a1a", emit_strength=12)
    for k, (dy, s) in enumerate(((-0.15, 0.18), (0.05, 0.24), (0.2, 0.16))):
        cone(0.09 * s / 0.2, s, (x + 0.38, y + dy, 0.18 + s / 2), material=fire)
    cylinder(0.05, 0.6, (x + 0.38, y, 0.12), (90, 0, 0), M("log", "#5a3a22", rough=0.8), verts=12)
    L = bpy.data.lights.new("fire_l", "POINT"); L.energy = 140; L.color = hexrgb("#ff9a4a"); L.shadow_soft_size = 0.3
    o = bpy.data.objects.new("fire_l", L); bpy.context.scene.collection.objects.link(o); o.location = (x + 0.8, y, 0.5)
    cols = ["#d23a34", "#2f8a52", "#d23a34"]
    for k, dy in enumerate((-0.5, 0.0, 0.5)):        # stockings hanging off the mantel
        sm = M("stock" + str(k), cols[k], rough=0.8, noise_bump=0.3)
        box((0.06, 0.16, 0.34), (x + 0.6, y + dy, 0.98), material=sm, bevel=0.03)
        box((0.06, 0.2, 0.1), (x + 0.6, y + dy + 0.05, 0.82), material=sm, bevel=0.03)
        box((0.07, 0.18, 0.07), (x + 0.6, y + dy, 1.15), material=M("cuff", "#f6f1e8", rough=0.9), bevel=0.02)
    g = M("garland", "#2f7a46", rough=0.8, noise_bump=0.5)
    for k in range(14):
        t = k / 13
        sphere(0.06, (x + 0.55, y - 0.85 + 1.7 * t, 1.27 + 0.03 * math.sin(k)), material=g, seg=10)


def bookshelf(x, y, rot=-90):
    """Against the right wall at x, centred at y (faces -x)."""
    wd = wood("#7a4e2a", "#5e3f2a", "shelfw", 3.0)
    box((0.35, 1.2, 2.0), (x - 0.17, y, 1.0), material=wd, bevel=0.02)
    rnd = random.Random(11)
    cols = ["#d9534f", "#34425c", "#f2b04a", "#46965a", "#8a4f9e", "#e8d7b0", "#3f7fbf"]
    for s in range(4):
        z0 = 0.12 + s * 0.48
        box((0.32, 1.12, 0.03), (x - 0.19, y, z0), material=M("shelfboard", "#8a5a3c"), bevel=0.0)
        yy = y - 0.52
        while yy < y + 0.5:
            w = rnd.uniform(0.04, 0.08); h = rnd.uniform(0.26, 0.38)
            box((0.24, w, h), (x - 0.25, yy + w / 2, z0 + 0.015 + h / 2), material=M("bk" + cols[int(yy * 97) % 7], cols[int(yy * 97) % 7], rough=0.7), bevel=0.005)
            yy += w + 0.006


def orrery(loc=(0, 0, 0), s=1.0, name="orr"):
    """A brass desk orrery: a glowing sun on a post, a long arm carrying Earth (and a tiny Moon). Returns the arm pivot."""
    x, y, z = loc
    br = M("brass", "#c9a04a", rough=0.25, metal=0.9)
    cylinder(0.13 * s, 0.03 * s, (x, y, z + 0.015 * s), material=br, verts=48)
    cylinder(0.012 * s, 0.22 * s, (x, y, z + 0.13 * s), material=br, verts=16)
    sun = sphere(0.07 * s, (x, y, z + 0.27 * s), material=M("orr_sun", "#ffd25a", emit="#ffb52a", emit_strength=14), seg=32)
    L = bpy.data.lights.new(name + "_l", "POINT"); L.energy = 18 * s; L.color = hexrgb("#ffcf7a"); L.shadow_soft_size = 0.05
    lo = bpy.data.objects.new(name + "_l", L); bpy.context.scene.collection.objects.link(lo); lo.location = (x, y, z + 0.27 * s)
    sun.visible_shadow = False
    piv = bpy.data.objects.new(name + "_pivot", None); bpy.context.scene.collection.objects.link(piv)
    piv.location = (x, y, z + 0.18 * s)
    arm = cylinder(0.006 * s, 0.26 * s, (0.13 * s, 0, 0), (0, 90, 0), br, verts=12)
    arm.parent = piv; arm.location = (0.13 * s, 0, 0)
    post = cylinder(0.006 * s, 0.09 * s, (0.26 * s, 0, 0.045 * s), material=br, verts=12)
    post.parent = piv; post.location = (0.26 * s, 0, 0.045 * s)
    em = M("orr_earth", "#3f8fe0", rough=0.35, coat=0.5)
    earth = sphere(0.05 * s, (0.26 * s, 0, 0.1 * s), material=em, seg=32)
    earth.parent = piv; earth.location = (0.26 * s, 0, 0.1 * s)
    for k in range(5):                               # green continents as low bumps
        a = k * 1.3
        c = sphere(0.02 * s, (0, 0, 0), scale=(1.0, 1.0, 1.0), material=M("orr_land", "#4fa35a", rough=0.6), seg=12)
        c.parent = earth
        c.location = (0.034 * s * math.cos(a), 0.034 * s * math.sin(a), 0.012 * s * math.sin(k * 2.1))
        c.scale = (0.9, 0.9, 0.9)
    moon = sphere(0.012 * s, (0.33 * s, 0, 0.12 * s), material=M("orr_moon", "#e8e4dc", rough=0.6), seg=16)
    moon.parent = piv; moon.location = (0.33 * s, 0, 0.12 * s)
    return piv, earth


def mug(loc, col):
    x, y, z = loc
    cylinder(0.045, 0.1, (x, y, z + 0.05), material=M("mug" + col, col, rough=0.3, coat=0.4), verts=24)
    cylinder(0.038, 0.01, (x, y, z + 0.095), material=M("cocoa", "#6a3d24", rough=0.2), verts=24)
    torus(0.025, 0.007, (x + 0.05, y, z + 0.05), (90, 0, 0), M("mug" + col, col, rough=0.3, coat=0.4))


def cookie_plate(loc):
    x, y, z = loc
    cylinder(0.11, 0.012, (x, y, z + 0.006), material=M("plate", "#f6f1e8", rough=0.2, coat=0.6), verts=32)
    for k in range(5):
        a = k * 1.25
        cylinder(0.032, 0.012, (x + 0.05 * math.cos(a), y + 0.05 * math.sin(a), z + 0.02 + 0.004 * k), material=M("cookie", "#c8873e", rough=0.8, noise_bump=0.5), verts=20)


def living_room(hdri=0.3):
    """Room x -3.2..3.2, y -6..3.0 (back wall y 3.0), ceiling 3.0. Sofa centre (0.9, 2.25) facing -y, seat top z 0.68.
    Coffee table (0.9, 1.05) top z 0.45 with the orrery at (0.75, 1.05, 0.45). Tree (-2.3, 2.3). Fireplace on the left wall
    centred y 0.2. Bookshelf on the right wall centred y 0.6. Returns (orrery pivot, earth)."""
    sunny(sky_top="#7fb6e6", sky_horizon="#eaf3fa", sun=2.6)
    # outside: a snowy garden and a neighbour's house (seen through the window)
    plane(80, 80, (0, 20, -0.01), material=M("snow", "#f4f7fb", rough=0.9, noise_bump=0.3), name="snow")
    house(5.5, 16.0, 3.6, 3.0, "#d9b38a", "#f1f4f8")
    for k_, (tx_, ty_) in enumerate(((-3.5, 16.0), (4.5, 18.0), (0.6, 22.0), (-8.0, 20.0))):
        tree(tx_, ty_, 3.0, 1.1, 2 + k_, "#3f6f4a")
        cone(1.0, 0.7, (tx_, ty_, 2.4), material=M("snowcap", "#f4f7fb", rough=0.8))
    planks = wood("#a8703f", "#86552e", "floor_wood", 5.0, 0.45)
    plane(6.6, 10.0, (0, -2.0, 0), material=planks, name="floor")
    wall = M("wall", "#efe0c4", rough=0.85)
    wall2 = M("wall2", "#e6d2b0", rough=0.85)
    box((6.6, 0.16, 3.0), (0, 3.08, 1.5), material=wall, bevel=0.0, name="back_wall")
    box((0.16, 10.0, 3.0), (-3.28, -2.0, 1.5), material=wall2, bevel=0.0, name="left_wall")
    box((0.16, 10.0, 3.0), (3.28, -2.0, 1.5), material=wall2, bevel=0.0, name="right_wall")
    box((6.6, 10.0, 0.14), (0, -2.0, 3.07), material=M("ceiling", "#f6eadb", rough=0.9), bevel=0.0, name="ceiling")
    box((6.6, 0.06, 0.14), (0, 2.98, 0.07), material=M("skirt", "#f6efe2", rough=0.5), bevel=0.01)
    # window above the sofa (a real hole onto the snowy garden), with string lights along its top
    glass_ = box((1.9, 0.3, 1.25), (0.9, 3.08, 1.9), material=M("win_glass", "#d8ecfb", rough=0.05, transmission=1.0, alpha=0.06), bevel=0.0, name="win_glass")
    md = bpy.data.objects["back_wall"].modifiers.new("hole", "BOOLEAN"); md.object = glass_; md.operation = "DIFFERENCE"
    fr = M("frame", "#f6efe2", rough=0.4)
    for (sx, sz, w, h) in ((0.9, 2.53, 2.0, 0.08), (0.9, 1.27, 2.0, 0.08), (-0.08, 1.9, 0.08, 1.33), (1.88, 1.9, 0.08, 1.33), (0.9, 1.9, 0.06, 1.25)):
        box((w, 0.2, h), (sx, 3.0, sz), material=fr, bevel=0.01)
    string_lights(-0.1, 1.9, 2.92, 2.62, sag=0.1, n=20)
    # pictures on the wall
    pm = emit_image("pic_m", pic_tex(), 0.9)
    box((0.8, 0.05, 0.62), (-1.0, 2.98, 1.95), material=wood("#7a4e2a", "#5e3f2a", "pic_frame", 3.0), bevel=0.02)
    box((0.68, 0.03, 0.5), (-1.0, 2.95, 1.95), material=M("pic1", "#e89a5a", rough=0.6), bevel=0.0)
    sphere(0.07, (-0.85, 2.92, 2.05), 1, M("pic_sun", "#fff0b0", rough=0.5), seg=12)
    box((0.66, 0.02, 0.16), (-1.0, 2.93, 1.78), material=M("pic_hill", "#3f6f78", rough=0.6), bevel=0.0)
    box((0.4, 0.05, 0.5), (2.65, 2.98, 1.85), material=wood("#7a4e2a", "#5e3f2a", "pic_frame", 3.0), bevel=0.02)
    box((0.3, 0.03, 0.4), (2.65, 2.95, 1.85), material=M("pic2", "#3f7fbf", rough=0.6), bevel=0.0)
    # rug, sofa, coffee table
    cylinder(1.6, 0.02, (0.6, 0.9, 0.01), material=M("rug", "#2f6f5a", rough=0.95, noise_bump=0.2), verts=64, bevel=0.005).scale = (1.25, 0.8, 1)
    cylinder(1.35, 0.022, (0.6, 0.9, 0.012), material=M("rug2", "#e8d7b0", rough=0.95, noise_bump=0.2), verts=64, bevel=0.005).scale = (1.25, 0.8, 1)
    sofa(0.9, 2.25)
    for n_, c in (("sofa_fab", "#b8433a"), ("sofa_cush", "#c9523f"), ("pillow", "#2f8a52")):
        m = bpy.data.materials.get(n_)
        if m:
            m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*hexrgb(c), 1)
    box((0.4, 0.14, 0.34), (1.75, 2.45, 0.86), (10, 0, -8), material=M("pillow2", "#f2d38a", rough=0.8), bevel=0.08)
    tw = wood("#b07a48", "#8a5a3c", "table", 4.0)
    box((1.3, 0.62, 0.06), (0.9, 1.05, 0.42), material=tw, bevel=0.02)
    for sx in (-0.55, 0.55):
        for sy in (-0.24, 0.24):
            cylinder(0.03, 0.4, (0.9 + sx, 1.05 + sy, 0.2), material=tw, verts=10)
    piv, earth = orrery((0.72, 1.02, 0.45), 1.0)
    mug((1.25, 0.95, 0.45), "#f6efe2"); mug((1.38, 1.15, 0.45), "#c8463a")
    cookie_plate((1.25, 1.22, 0.45))
    # the tree, presents, fireplace, bookshelf, lamp, plant
    xmas_tree((-2.3, 2.3, 0), 2.4)
    for (px, py, s, c, r_, rot) in ((-2.0, 1.55, (0.4, 0.34, 0.3), "#d23a34", "#ffd25a", 12), (-2.6, 1.5, (0.3, 0.3, 0.22), "#3f7fbf", "#f4f1ea", -8),
                                    (-1.65, 1.95, (0.26, 0.26, 0.34), "#2f8a52", "#d23a34", 30), (-2.35, 1.2, (0.24, 0.2, 0.16), "#f2b04a", "#d23a34", 4)):
        present((px, py, 0), s, c, r_, rot)
    fireplace(-3.2, 0.1)
    bookshelf(3.2, 0.5)
    lamp(2.75, 2.5)
    plant(2.85, -0.6, 1.0)
    cylinder(0.32, 0.04, (0.9, 0.9, 2.98), material=M("ceil_lamp", "#fff3d6", emit="#ffe2b0", emit_strength=3.0), verts=48)
    # light: a warm key from front-left, cool daylight from the window, a soft ceiling fill
    area_light((-2.0, -3.2, 2.6), (0.4, 2.0, 0.9), 520, 3.5, "#ffe2c2", "key")
    area_light((2.6, -2.5, 2.4), (0.4, 2.0, 0.9), 160, 3, "#cfe0ff", "fill")
    area_light((0.9, 2.6, 1.9), (0.9, 0.0, 0.8), 140, 1.6, "#dfeeff", "window")
    pt = bpy.data.lights.new("room_l", "AREA"); pt.energy = 260; pt.color = hexrgb("#ffd9a8"); pt.size = 2.0
    po = bpy.data.objects.new("room_l", pt); bpy.context.scene.collection.objects.link(po); po.location = (0.6, 0.0, 2.9)
    drop_cams()
    return piv, earth


# ------------------------------------------------------------------ the airliner cabin
def sky_tex():
    def d_(im, d):
        W, H = im.size
        for y in range(H):
            t = y / H
            d.line([(0, y), (W, y)], fill=(int(70 + 120 * t), int(140 + 90 * t), int(230 + 20 * t)))
    return _tex("sky", (64, 512), d_)


def seat(x, y, col="#2f5a9a", name="seat"):
    fab = M("seatfab" + col, col, rough=0.85, noise_bump=0.2)
    frame = M("seatframe", "#9aa3ad", rough=0.35, metal=0.6)
    box((0.44, 0.5, 0.14), (x, y, 0.47), material=fab, bevel=0.05)
    back = box((0.44, 0.14, 0.78), (x, y + 0.27, 0.92), (-10, 0, 0), material=fab, bevel=0.05)
    box((0.38, 0.16, 0.2), (x, y + 0.26, 1.24), (-10, 0, 0), material=M("headcover", "#f2f2ee", rough=0.8), bevel=0.04)
    for sx in (-0.24, 0.24):
        box((0.05, 0.42, 0.04), (x + sx, y + 0.02, 0.66), material=frame, bevel=0.01)
    box((0.4, 0.06, 0.06), (x, y - 0.1, 0.38), material=frame, bevel=0.01)
    return back


def cabin(clouds=True):
    """Fuselage along +y. Floor z 0, aisle x -0.35..0.35, seat rows at y = -1.2 + 0.85*k (3 seats each side).
    Windows on the right wall (x 1.72) and left wall (x -1.72) at z 1.15 per row. The hero tray table is on the back of
    the right aisle seat of row 2 (y 0.5), for the row-3 window passenger; the cola glass at (1.03, 0.96, 0.84).
    Returns the clouds group (an empty to animate along -y)."""
    world_color(hexrgb("#bcd8f5"), 0.8)
    wall = M("cab_wall", "#e4e2dc", rough=0.6)
    carpet = M("carpet", "#3a4a6a", rough=0.95, noise_bump=0.3)
    plane(3.6, 14, (0, 2.0, 0), material=M("cab_floor", "#8a929c", rough=0.8))
    plane(0.75, 14, (0, 2.0, 0.005), material=carpet)
    sky = emit_image("sky_m", sky_tex(), 1.6)
    for side in (-1, 1):
        w = box((0.12, 14, 2.0), (side * 1.78, 2.0, 1.0), material=wall, bevel=0.0, name=f"wall{side}")
        cut = []
        for k in range(9):
            yy = -1.2 + 0.85 * k
            c = cylinder(0.17, 0.5, (side * 1.78, yy, 1.4), (0, 90, 0), wall, verts=32, bevel=0.0)
            c.scale = (1.0, 0.72, 1.0)
            cut.append(c)
            torus(0.17, 0.02, (side * 1.71, yy, 1.4), (0, 90, 0), M("winframe", "#d8dde2", rough=0.4)).scale = (1.0, 0.72, 1.0)
            box((0.03, 0.28, 0.06), (side * 1.7, yy, 1.58), material=M("shade", "#e0e3e6", rough=0.5), bevel=0.01)
        for c in cut:
            md = w.modifiers.new("h", "BOOLEAN"); md.operation = "DIFFERENCE"; md.object = c
            c.hide_render = True
        # sloped upper wall and the overhead bins
        box((0.12, 14, 0.7), (side * 1.62, 2.0, 2.25), (0, side * -32, 0), material=wall, bevel=0.0)
        box((0.5, 14, 0.34), (side * 1.25, 2.0, 2.3), material=M("bins", "#e9ecef", rough=0.4, coat=0.3), bevel=0.03)
        for k in range(10):
            box((0.02, 0.02, 0.32), (side * 0.99, -1.6 + 0.85 * k, 2.3), material=M("binline", "#c9ced4"), bevel=0.0)
        # sky planes outside the windows
        plane(14, 6, (side * 3.2, 2.0, 1.4), (90, 0, 90), sky)
    box((2.0, 14, 0.12), (0, 2.0, 2.62), material=M("cab_ceil", "#f8f8f6", rough=0.5), bevel=0.0)
    box((0.5, 14, 0.04), (0, 2.0, 2.56), material=M("cablight", "#fff0d8", emit="#ffe8c8", emit_strength=3.0), bevel=0.0)
    for k in range(9):
        yy = -1.2 + 0.85 * k
        for sx in (0.58, 1.03, 1.48):
            seat(sx, yy, "#2f5a9a" if k % 3 else "#355f9f")
        for sx in (-0.58, -1.03, -1.48):
            seat(sx, yy, "#2f5a9a" if k % 3 else "#355f9f")
    # the hero tray table (folded down from the back of row 2's right aisle-side seat), with a glass of cola + ice
    tray = box((0.42, 0.3, 0.025), (1.03, 0.93, 0.82), material=M("tray", "#d6d9dc", rough=0.4), bevel=0.01)
    gl = M("glass_cup", "#ffffff", rough=0.02, transmission=1.0, alpha=0.3)
    cylinder(0.045, 0.14, (1.03, 0.96, 0.904), material=gl, verts=32, bevel=0.003)
    cola = cylinder(0.041, 0.1, (1.03, 0.96, 0.885), material=M("cola", "#4a1d0e", rough=0.05, coat=0.8), verts=32, bevel=0.0)
    for k in range(3):
        box((0.025, 0.025, 0.025), (1.02 + 0.02 * (k - 1), 0.96 + 0.012 * (k % 2), 0.935), (k * 20, k * 15, k * 30),
            material=M("ice", "#e8f6ff", rough=0.05, transmission=0.8, alpha=0.6), bevel=0.006)
    box((0.12, 0.12, 0.004), (1.15, 0.9, 0.835), (0, 0, 12), material=M("napkin", "#f6f1e8", rough=0.9), bevel=0.0)
    # clouds outside (a group to slide past)
    grp = bpy.data.objects.new("clouds", None); bpy.context.scene.collection.objects.link(grp)
    if clouds:
        rnd = random.Random(5)
        cm = M("cloud", "#ffffff", rough=1.0, emit="#ffffff", emit_strength=0.6)
        for side in (-1, 1):
            for k in range(26):
                c = sphere(rnd.uniform(0.6, 1.2), (side * rnd.uniform(2.6, 3.0), rnd.uniform(-4, 14), rnd.uniform(0.2, 0.8)),
                           scale=(0.4, 1.8, 0.5), material=cm, seg=16)
                c.parent = grp
    area_light((0, 0.0, 2.4), (0, 2.0, 0.6), 260, 2.0, "#fff0dc", "k1")
    area_light((0, 3.0, 2.4), (0, 4.0, 0.6), 220, 2.0, "#fff0dc", "k2")
    area_light((0.0, -2.6, 1.6), (0.6, 1.5, 0.9), 180, 2.5, "#ffe8d0", "fill")
    for side in (-1, 1):
        area_light((side * 2.4, 1.5, 1.2), (0, 1.5, 0.9), 220, 3.0, "#dceaff", f"win{side}")
    drop_cams()
    return grp
