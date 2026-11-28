# 2026-11-28-L Deep Dive (16:9): "Why Can't Your Turkey Fly?".
# Sets at 1920x1080 (our own designs, built from primitives): a modern turkey barn full of white farm turkeys (wide down
# the aisle, mid, low close), an autumn forest at dawn with a wild flock and birds roosting in a big oak (wide, up into
# the oak), a Mesoamerican village with a turkey pen (reconstruction; wide + pen), a 1930s farmyard with bronze turkeys
# (reconstruction), Franklin's 1784 writing desk by candlelight (reconstruction; wide + close). Cut-out: a roast turkey on
# a platter. The turkeys are the ones from the 11-26 Short (jobs/2026-11-26-a/shots/turkeykit.py); the town cafe plates
# and the wild/farm turkey cut-outs are reused from earlier jobs.
import math, os, random

# town helpers (house, bush, seg, drop_cams, prop_scene ...) from the sugar-cube Short, as in the 11-14 Deep Dive
_src = open(os.path.join(ROOT, "jobs/2026-11-11-a/assets.py")).read().split("\ncafe_plates()\n")[0]
exec(compile(_src, "a_helpers", "exec"), globals())
_tk = open(os.path.join(ROOT, "jobs/2026-11-26-a/shots/turkeykit.py")).read()
_tk = _tk.replace("def tree(", "def ttree(").replace(" tree((", " ttree((")
exec(compile(_tk, "turkeykit", "exec"), globals())

W, H = 1920, 1080


def shoot(name, loc, tgt, lens, fs=0, samples=40, dutch_deg=0):
    drop_cams()
    cam, _ = camera(loc, tgt, lens=lens, fstop=fs)
    if dutch_deg:
        dutch(cam, dutch_deg)
    still("plate_" + name, W, H, samples)


def stand(root, pivots):
    """Standing pose without keyframes: folded wings shown, flight wings hidden."""
    for f in root["folds"]:
        fo = bpy.data.objects[f]
        fo.scale = tuple(fo["sc"])
    for pv, _ in pivots:
        pv.scale = (0.001, 0.001, 0.001)


def clone(root, loc, rz, s=1.0):
    """Linked copy of a turkey hierarchy (meshes shared) at loc, turned rz degrees."""
    new = {}
    for o in [root] + list(root.children_recursive):
        c = o.copy()
        bpy.context.scene.collection.objects.link(c)
        new[o.name] = c
    for o in [root] + list(root.children_recursive):
        if o.parent is not None and o.parent.name in new:
            new[o.name].parent = new[o.parent.name]
    r = new[root.name]
    r.location = loc
    r.rotation_euler = (0, 0, math.radians(rz))
    r.scale = (s, s, s)
    return r


def flock(root, spots, rnd, s=(0.9, 1.1)):
    for (x, y) in spots:
        clone(root, (x, y, 0), rnd.uniform(0, 360), rnd.uniform(*s))


def sun_light(energy=4.0, color="#fff0dc", rot=(50, -10, -40), name="sun"):
    d = bpy.data.lights.new(name, "SUN")
    d.energy = energy
    d.color = hexrgb(color)
    d.angle = math.radians(3)
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    return o


# ------------------------------------------------------------------ the modern turkey barn
def barn():
    reset(W, H, 30, 0.1, samples=40, bloom=0.2, exposure=0.1)
    world_color(hexrgb("#d9e4ee"), 0.6)
    plane(60, 80, (0, 10, 0), material=mat("shavings", "#e2c98e", rough=0.95, noise_bump=0.5), name="floor")
    rnd = random.Random(5)
    for k in range(260):                                             # wood shavings / straw bits
        cylinder(0.008, rnd.uniform(0.1, 0.25), (rnd.uniform(-3.5, 3.5), rnd.uniform(-2, 12), 0.01), (90, 0, rnd.uniform(0, 180)),
                 mat(f"sv{k % 3}", ("#f0d27a", "#c9a24a", "#e8c060")[k % 3], rough=0.9), verts=6, bevel=0)
    wall = mat("barn_wall", "#e9ecef", rough=0.6, metal=0.2)
    box((0.2, 40, 2.4), (-5.0, 12, 1.2), material=wall, bevel=0)
    box((0.2, 40, 2.4), (5.0, 12, 1.2), material=wall, bevel=0)
    box((10.4, 0.2, 4.5), (0, 32, 2.2), material=wall, bevel=0)
    # side curtains open: a long strip of daylight on both sides
    for sx in (-5.0, 5.0):
        box((0.12, 40, 0.9), (sx, 12, 2.85), material=glow("#eef6ff", 2.6, "curtain_light"), bevel=0)
    roof = mat("barn_roof", "#c9ced4", rough=0.5, metal=0.4)
    for side in (-1, 1):
        r = box((5.8, 40, 0.08), (side * 2.6, 12, 4.3), (0, side * 16, 0), roof, bevel=0)
    truss = wood("#c9a06a", "#9a7444", "truss", 4.0)
    for k in range(14):
        y = -2 + k * 2.6
        box((10, 0.12, 0.14), (0, y, 3.3), material=truss, bevel=0.01)
        box((0.12, 0.12, 1.4), (0, y, 3.95), material=truss, bevel=0.01)
        sphere(0.09, (-2.2, y, 3.05), 1, mat("bulb", "#fff2d0", emit="#ffe2a0", emit_strength=8.0), seg=16)
        sphere(0.09, (2.2, y, 3.05), 1, mat("bulb", "#fff2d0", emit="#ffe2a0", emit_strength=8.0), seg=16)
    # feeder lines (pipe + red pans) and water lines (thin pipe + cups) either side of the aisle
    red = mat("pan_red", "#c8322b", rough=0.4)
    pipe = metal("#b8bec6", 0.3, "pipe")
    for x in (-2.8, 2.8):
        cylinder(0.04, 40, (x, 12, 1.35), (90, 0, 0), pipe, verts=12, bevel=0)
        for k in range(16):
            y = -1 + k * 2.2
            cylinder(0.03, 1.1, (x, y, 0.8), material=pipe, verts=10, bevel=0)
            lathe([(0, 0), (0.32, 0), (0.36, 0.1), (0.3, 0.12), (0.0, 0.12)], 32, (x, y, 0.16), red, 1, f"pan{x}{k}")
    for x in (-1.5, 1.5):
        cylinder(0.02, 40, (x, 12, 1.15), (90, 0, 0), pipe, verts=10, bevel=0)
    # the flock: white farm turkeys everywhere except a walkway down the middle near the camera
    tk, pv = turkey(0.85, False, "farm")
    stand(tk, pv)
    tk.location = (0.9, 1.0, 0)
    tk.rotation_euler = (0, 0, math.radians(200))
    spots = []
    while len(spots) < 70:
        x, y = rnd.uniform(-4.4, 4.4), rnd.uniform(-0.5, 28)
        if abs(x) < 0.75 and y < 9:
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < 0.8 for a, b in spots):
            continue
        spots.append((x, y))
    flock(tk, spots, rnd)
    area_light((0, -3, 3.0), (0, 4, 0.8), 700, 4, "#fff0dc", "key")
    area_light((-3, 6, 2.6), (0, 6, 0.5), 400, 4, "#eef6ff", "fill")
    shoot("barn_wide", (0.0, -4.0, 1.7), (0.0, 10.0, 0.7), 26, 0, 40)
    shoot("barn_mid", (-1.2, -1.6, 1.25), (0.6, 4.0, 0.6), 30, 4.0, 40)
    shoot("barn_low", (1.7, -1.3, 0.5), (0.9, 1.3, 0.6), 28, 2.4, 44)


# ------------------------------------------------------------------ autumn forest at dawn, wild flock
def forest():
    reset(W, H, 30, 0.1, samples=40, bloom=0.3, exposure=0.15)
    world_color(hexrgb("#a9cdee"), 0.9)
    plane(200, 200, (0, 0, 0), material=mat("leaf_litter", "#9a6a3a", rough=0.95, noise_bump=0.6), name="ground")
    rnd = random.Random(12)
    leafc = ("#e0702e", "#c8322b", "#f2b04a", "#b5533c")
    for k in range(320):                                             # fallen leaves
        x, y = rnd.uniform(-9, 9), rnd.uniform(-3, 18)
        o = sphere(1.0, (x, y, 0.01), (0.09, 0.06, 0.005), mat(f"fl{k % 4}", leafc[k % 4], rough=0.8), seg=8)
        o.rotation_euler = (0, 0, rnd.uniform(0, 3.14))
    for k in range(34):                                              # the wood behind
        x = rnd.uniform(-22, 22)
        y = rnd.uniform(9, 40)
        if abs(x) < 2.5 and y < 14:
            continue
        ttree((x, y, 0), rnd.uniform(6, 10), colors=leafc[:3], seed=k, name=f"ft{k}", r=rnd.uniform(1.4, 2.4))
    for k in range(6):
        sphere(16, (rnd.uniform(-60, 60), rnd.uniform(70, 90), -6), (1.6, 1.0, 0.6), mat("hill2", "#b98a5a", rough=0.95), seg=32)
    # the big oak (left) with three roosting turkeys on its branches
    bark = mat("oak_bark", "#5b3e2b", rough=0.9)
    cylinder(0.55, 9.0, (-3.2, 7.0, 4.5), (0, 0, 0), bark, verts=24, bevel=0, name="oak")
    cylinder(0.16, 3.6, (-1.6, 7.0, 4.4), (0, 70, 0), bark, verts=16, bevel=0, name="br1")
    cylinder(0.14, 3.0, (-4.6, 7.0, 5.6), (0, -68, 0), bark, verts=16, bevel=0, name="br2")
    cylinder(0.12, 2.8, (-2.0, 6.6, 6.6), (20, 75, 0), bark, verts=16, bevel=0, name="br3")
    for k in range(10):
        sphere(rnd.uniform(1.2, 1.9), (-3.2 + rnd.uniform(-2.6, 2.6), 7.2 + rnd.uniform(-0.8, 1.0), rnd.uniform(7.6, 9.4)), (1.2, 1.0, 0.8),
               mat(f"oakl{k % 3}", leafc[k % 3], rough=0.8, sss=0.15), seg=24)
    wt, wpv = turkey(1.0, True, "wild", tail_open=False)
    stand(wt, wpv)
    wt.location = (1.4, 3.2, 0)
    wt.rotation_euler = (0, 0, math.radians(160))
    for (x, y, z, rz) in ((-0.6, 7.0, 4.62, 190), (-5.4, 7.0, 5.95, 20), (-1.1, 6.7, 6.95, 200)):
        r = clone(wt, (x, y, z - 0.18), rz, 0.95)
    # a strutting tom with his tail fanned, and the flock foraging
    tom, tpv = turkey(1.1, True, "tom", tail_open=True)
    stand(tom, tpv)
    tom.location = (-0.6, 5.0, 0)
    tom.rotation_euler = (0, 0, math.radians(215))
    for (x, y, rz) in ((2.6, 6.2, 250), (3.6, 4.4, 120), (0.2, 9.0, 300), (4.6, 8.4, 200), (-1.8, 11.0, 80), (2.0, 12.5, 160)):
        clone(wt, (x, y, 0), rz, rnd.uniform(0.9, 1.05))
    sun_light(4.2, "#ffc98a", (76, -6, -55))
    area_light((-3, -2, 4), (0, 5, 1), 700, 5, "#ffd9a8", "warmfill")
    shoot("forest_wide", (0.6, -5.5, 1.6), (0.4, 6.0, 1.6), 26, 0, 40)
    shoot("forest_roost", (0.4, -1.0, 0.9), (-2.6, 7.0, 5.4), 24, 0, 40)
    shoot("forest_ground", (2.4, -0.6, 0.45), (0.0, 5.0, 0.7), 34, 3.2, 44)


# ------------------------------------------------------------------ Mesoamerican village (reconstruction)
def hut(x, y, r=1.3, rz=0):
    adobe = mat("adobe", "#c99a6a", rough=0.95, noise_bump=0.4)
    thatch = mat("thatch", "#c9a45a", rough=0.95, noise_bump=0.7)
    cylinder(r, 1.6, (x, y, 0.8), material=adobe, verts=32, bevel=0.02)
    cone(r * 1.35, 1.6, (x, y, 2.35), material=thatch)
    box((0.6, 0.1, 1.1), (x + r * math.sin(math.radians(rz)), y - r * math.cos(math.radians(rz)) + 0.02, 0.55), (0, 0, rz),
        mat("doorway", "#2a1a10", rough=0.9), bevel=0)


def village(pen_only=False):
    reset(W, H, 30, 0.1, samples=40, bloom=0.2, exposure=0.1)
    world_color(hexrgb("#bfdcf2"), 0.9)
    plane(200, 200, (0, 0, 0), material=mat("earth", "#b88a5a", rough=0.95, noise_bump=0.5), name="ground")
    rnd = random.Random(21)
    for (x, y, r, rz) in ((-5.5, 8.0, 1.4, 20), (5.8, 9.5, 1.3, -25), (-2.4, 13.0, 1.2, 0), (8.5, 5.0, 1.2, -50), (-8.6, 4.4, 1.3, 40)):
        hut(x, y, r, rz)
    # a stepped stone platform far behind
    stone = mat("stone", "#cfc3a8", rough=0.9, noise_bump=0.3)
    for k in range(5):
        box((14 - 2.4 * k, 9 - 1.6 * k, 1.0), (1.5, 30, 0.5 + k), material=stone, bevel=0.03)
    box((1.6, 2.4, 1.2), (1.5, 30, 5.6), material=mat("temple", "#e8dcc2", rough=0.9), bevel=0.03)
    # maize patch (left) and trees
    for k in range(60):
        x, y = rnd.uniform(-12, -7.5), rnd.uniform(9, 16)
        h = rnd.uniform(1.4, 2.0)
        cylinder(0.03, h, (x, y, h / 2), material=mat("stalk", "#7aa04a", rough=0.8), verts=6, bevel=0)
        sphere(1.0, (x + 0.15, y, h * 0.7), (0.25, 0.05, 0.04), mat("mleaf", "#6f9a3e", rough=0.8), seg=8)
    for k in range(10):
        tree(rnd.choice([-1, 1]) * rnd.uniform(11, 20), rnd.uniform(10, 26), rnd.uniform(4, 6), 1.6, seed=30 + k, col="#4f8a3e")
    for k in range(4):
        sphere(18, (rnd.uniform(-60, 60), rnd.uniform(70, 90), -8), (1.6, 1.0, 0.6), mat("hill", "#7d9a5a", rough=0.95), seg=32)
    # the turkey pen: a ring of sticks with a woven rail, clay pots and a water bowl
    stick = wood("#7a5232", "#553820", "stick", 3.0)
    px, py, pr = 1.6, 4.6, 2.1
    for k in range(40):
        a = k / 40 * 2 * math.pi
        if 4.3 < a < 5.1:
            continue                                                 # the opening towards the camera side
        cylinder(0.035, 1.0, (px + pr * math.cos(a), py + pr * math.sin(a), 0.5), material=stick, verts=8, bevel=0)
    for z in (0.45, 0.85):
        t = torus(pr, 0.025, (px, py, z), (0, 0, 0), stick)
    clay = mat("clay", "#b5533c", rough=0.8)
    for (x, y, s) in ((-1.4, 3.0, 0.3), (-1.0, 3.4, 0.22), (4.6, 3.6, 0.26)):
        lathe([(0, 0), (s * 0.6, 0), (s, s * 0.6), (s * 0.7, s * 1.3), (s * 0.5, s * 1.45), (0, s * 1.45)], 24, (x, y, 0), clay, 1, f"pot{x}")
    lathe([(0, 0), (0.4, 0), (0.45, 0.12), (0, 0.12)], 24, (1.0, 4.2, 0), clay, 1, "waterbowl")
    wt, wpv = turkey(0.85, True, "mx", tail_open=False)
    stand(wt, wpv)
    wt.location = (1.0, 4.9, 0)
    wt.rotation_euler = (0, 0, math.radians(230))
    for (x, y, rz) in ((2.4, 4.0, 120), (2.0, 5.8, 300), (0.6, 5.6, 40), (2.9, 5.2, 200)):
        clone(wt, (x, y, 0), rz, rnd.uniform(0.9, 1.05))
    sun_light(4.0, "#fff0d0", (55, -12, -30))
    area_light((-3, -4, 4), (0, 4, 1), 500, 5, "#ffe2b8", "fill")
    shoot("village_wide", (-0.6, -6.5, 1.75), (0.8, 7.0, 1.3), 26, 0, 40)
    shoot("village_pen", (0.2, -0.4, 1.35), (1.6, 4.8, 0.45), 30, 3.2, 40)


# ------------------------------------------------------------------ 1930s farmyard (reconstruction)
def farm1930():
    reset(W, H, 30, 0.1, samples=40, bloom=0.2, exposure=0.1)
    field_set(seed=8, stripes=False, side_trees=True)
    redw = wood("#b5533c", "#8a3a2a", "barnred", 4.0, 0.7)
    bx, by = -5.0, 13.0
    box((6.0, 5.0, 3.4), (bx, by, 1.7), material=redw, bevel=0.03)
    rm = mat("barnroof", "#4a4f57", rough=0.6)
    for side in (-1, 1):
        box((3.75, 5.4, 0.14), (bx + side * 1.5, by, 4.25), (0, side * 35, 0), rm, bevel=0.02)
    box((1.8, 0.1, 2.4), (bx, by - 2.52, 1.2), material=mat("barndoor", "#efe3c8", rough=0.7), bevel=0.02)
    post = wood("#c9a06a", "#9a7444", "fence", 4.0)
    for k in range(16):
        x = -6 + k * 1.0
        box((0.1, 0.1, 1.0), (x, 2.6, 0.5), material=post, bevel=0.01)
    for z in (0.45, 0.85):
        box((15.5, 0.06, 0.1), (1.5, 2.6, z), material=post, bevel=0.01)
    rnd = random.Random(31)
    bz, bpv = turkey(0.95, True, "bronze", tail_open=False)
    stand(bz, bpv)
    bz.scale = (1.12, 1.25, 1.05)                                   # the broad-breasted bronze: a heavier body
    bz.location = (0.6, 5.2, 0)
    bz.rotation_euler = (0, 0, math.radians(200))
    for (x, y, rz) in ((2.2, 5.8, 120), (-0.8, 6.4, 310), (3.4, 7.2, 220), (1.4, 8.2, 60), (4.8, 5.4, 160), (-1.6, 4.6, 20)):
        clone(bz, (x, y, 0), rz, rnd.uniform(0.95, 1.08))
    shoot("farm1930", (0.6, -1.6, 1.25), (1.0, 6.0, 0.8), 30, 0, 40)


# ------------------------------------------------------------------ Franklin's writing desk, 1784 (reconstruction)
def letter_tex(path):
    from PIL import Image as PI, ImageDraw as PD
    im = PI.new("RGB", (900, 1200), (236, 224, 196))
    d = PD.Draw(im)
    rnd = random.Random(4)
    for row in range(26):
        y = 120 + row * 40
        x = 80
        while x < 820:
            w = rnd.randint(30, 110)
            d.line([(x, y), (x + w, y + rnd.randint(-2, 2))], fill=(70, 52, 38), width=3)
            x += w + rnd.randint(14, 26)
    im.save(path)
    return path


def desk():
    reset(W, H, 30, 0.1, samples=48, bloom=0.4, exposure=0.0)
    world_color(hexrgb("#141a26"), 0.9)
    plane(30, 30, (0, 0, 0), material=wood("#5a3a22", "#3a2414", "dfloor", 1.5, 0.6), name="floor")
    box((14, 0.3, 6), (0, 3.2, 3), material=mat("dwall", "#6e5a44", rough=0.9, noise_bump=0.2), bevel=0)
    # window with blue night
    box((1.6, 0.1, 2.0), (-2.6, 3.02, 2.2), material=glow("#3a5a8a", 0.8, "night_win"), bevel=0)
    for dx in (-0.4, 0.4):
        box((0.06, 0.12, 2.0), (-2.6 + dx, 2.98, 2.2), material=wood("#3a2414", "#2a180c", "mull", 2.0), bevel=0.01)
    top = wood("#7a4a2a", "#4a2a14", "desktop", 3.0)
    box((2.2, 1.0, 0.08), (0, 1.2, 0.8), material=top, bevel=0.02)
    for (x, y) in ((-1.0, 0.8), (1.0, 0.8), (-1.0, 1.6), (1.0, 1.6)):
        box((0.08, 0.08, 0.78), (x, y, 0.39), material=top, bevel=0.01)
    tex = letter_tex(os.path.join(ASSETS, "tex_letter.png"))
    o = plane(0.42, 0.56, (0.1, 1.05, 0.845), (0, 0, -8), material=mat("letter", "#ffffff", rough=0.8, image=tex), name="letter")
    if not o.data.uv_layers:
        o.data.uv_layers.new()
    plane(0.4, 0.54, (0.55, 1.25, 0.842), (0, 0, 12), material=mat("sheet2", "#e8dcc0", rough=0.8))
    # candle + flame, inkwell, quill, wax seal, books
    cylinder(0.09, 0.04, (-0.55, 1.25, 0.86), material=metal("#c9a24a", 0.3, "brass"), verts=32)
    cylinder(0.035, 0.32, (-0.55, 1.25, 1.0), material=mat("wax", "#f6efe2", rough=0.5, sss=0.3), verts=24)
    sphere(0.03, (-0.55, 1.25, 1.2), (0.7, 0.7, 1.6), mat("flame", "#ffd890", emit="#ffb040", emit_strength=40.0), seg=16)
    pt = bpy.data.lights.new("candle", "POINT"); pt.energy = 160; pt.color = hexrgb("#ffb860"); pt.shadow_soft_size = 0.05
    lo = bpy.data.objects.new("candle", pt); bpy.context.scene.collection.objects.link(lo); lo.location = (-0.55, 1.2, 1.26)
    cylinder(0.06, 0.08, (0.45, 0.9, 0.88), material=glass("#2a3a4a"), verts=24)
    q = cylinder(0.006, 0.42, (0.55, 0.95, 1.02), (30, 0, 25), mat("shaft", "#efe7d6", rough=0.5), verts=8, bevel=0)
    f = sphere(1.0, (0.62, 1.03, 1.12), (0.02, 0.06, 0.16), mat("vane", "#f6f3ea", rough=0.6), seg=16)
    f.rotation_euler = (math.radians(30), 0, math.radians(25))
    cylinder(0.03, 0.01, (0.3, 0.92, 0.85), material=mat("seal", "#9a1f1f", rough=0.4), verts=24)
    for k, c in enumerate(("#7c2533", "#34425c", "#5a4636")):
        box((0.5, 0.34, 0.08), (0.75, 1.55, 0.88 + k * 0.08), (0, 0, 4 * k), mat(f"book{k}", c, rough=0.7), bevel=0.01)
    # chair
    cw = wood("#6e4226", "#46280f", "chair", 3.0)
    box((0.5, 0.55, 0.06), (1.45, 1.1, 0.5), material=cw, bevel=0.02)
    box((0.06, 0.55, 0.7), (1.68, 1.1, 0.88), material=cw, bevel=0.02)
    area_light((1.8, -2.0, 2.4), (0, 1.2, 0.9), 380, 3, "#8fa8d8", "moon_fill")
    area_light((-2.0, -1.0, 2.2), (-1.4, 1.0, 1.0), 220, 2, "#ffb860", "warm_side")
    shoot("desk_wide", (0.9, -2.8, 1.6), (-0.1, 1.4, 1.0), 30, 3.0, 48)
    shoot("desk_close", (0.25, 0.35, 1.28), (0.1, 1.05, 0.85), 40, 1.8, 56)


# ------------------------------------------------------------------ cut-out: roast turkey on a platter
def roast_sprite():
    reset(900, 700, samples=40, transparent=True, bloom=0.2)
    world_hdri("studio", 0.5, backdrop=None)
    area_light((-2, -3, 3), (0, 0, 0.3), 600, 3, "#fff0dc", "k")
    area_light((2.5, 2.5, 2), (0, 0, 0.3), 300, 2, "#dbe8ff", "r")
    skin = mat("roast", "#a8561e", rough=0.25, coat=0.8, sss=0.1)
    lathe([(0, 0), (0.62, 0), (0.66, 0.04), (0.6, 0.05), (0, 0.05)], 48, (0, 0, 0), mat("platter", "#f6f3ea", rough=0.2, coat=0.6), 1, "platter")
    sphere(0.32, (0, 0, 0.27), (1.3, 1.0, 0.75), skin, seg=48)
    for side in (1, -1):
        sphere(1.0, (0.34, side * 0.2, 0.22), (0.2, 0.09, 0.09), skin, seg=24).rotation_euler = (0, math.radians(-25), side * 0.3)
        sphere(0.05, (0.53, side * 0.24, 0.3), 1, mat("bone", "#f6efe2", rough=0.4), seg=16)
        sphere(1.0, (-0.05, side * 0.3, 0.3), (0.18, 0.06, 0.08), skin, seg=24)
    for k in range(6):
        a = k / 6 * 2 * math.pi
        sphere(0.06, (0.5 * math.cos(a), 0.45 * math.sin(a), 0.08), 1, mat(f"veg{k % 2}", ("#e0702e", "#6f9a3e")[k % 2], rough=0.6), seg=16)
    camera((1.1, -1.9, 1.2), (0, 0, 0.2), lens=45, fstop=0)
    still("roast_turkey", 900, 700, 40, transparent=True, crop=True)


only = os.environ.get("BK_ONLY", "")
for name, fn in (("barn", barn), ("forest", forest), ("village", village), ("farm", farm1930), ("desk", desk), ("roast", roast_sprite)):
    if not only or name in only.split(","):
        fn()
