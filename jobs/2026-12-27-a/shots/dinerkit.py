# Shared builder for 2026-12-27-a ("Your fridge doesn't make cold. It's a heater."). Two sets, all fictional:
# diner(): the back kitchen of the BLUE PLATE DINER the day after Christmas: white subway tile, a steel prep line with a
#   glowing flat-top grill and a hood, a tall two-door steel fridge (doors on hinges, cold blue light and leftovers
#   inside: a turkey on a platter, pies, milk bottles, jars), a ticket rail, a big wall thermometer, pots, a small tree.
# cutaway(): the mechanism stage: a giant fridge with its side cut open on a navy studio floor; the refrigerant loop as
#   glass tubes: icy evaporator coils inside the box, a black compressor at the bottom back, a zig-zag condenser on the
#   back that glows hot orange. loop_points() gives the path for the glowing refrigerant dots.
# Built in the November reference way (jobs/2026-11-29-a / 2026-11-30-a: dressed Blender sets, plates, cut-outs).
# Reuses the M/_tex/tree/string_lights helpers of 2026-12-17-a's kit (exec'd; textures regenerated here).
import math, os, random
exec(open(os.path.join(ROOT, "jobs/2026-12-17-a/shots/giftkit.py")).read())
_KDIR = os.path.join(ROOT, "jobs/2026-12-27-a/assets")


def dinersign_tex():
    def d_(im, d):
        W, H = im.size
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=40, fill=(30, 74, 140))
        d.rounded_rectangle([16, 16, W - 17, H - 17], radius=28, outline=(255, 214, 120), width=8)
        d.text((W / 2, H * 0.5), "BLUE PLATE", font=_font("Anton-Regular.ttf", 190), fill=(255, 246, 226), anchor="mm")
    return _tex("dinersign", (1200, 300), d_)


def therm_tex(hot=True):
    """A big wall thermometer face: a red column and a few tick marks (no words except the reading)."""
    def d_(im, d):
        W, H = im.size
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=40, fill=(246, 242, 232))
        d.rounded_rectangle([W / 2 - 34, 60, W / 2 + 34, H - 170], radius=34, fill=(222, 226, 230))
        top = 120 if hot else 380
        d.rounded_rectangle([W / 2 - 22, top, W / 2 + 22, H - 170], radius=22, fill=(214, 40, 48))
        d.ellipse([W / 2 - 70, H - 230, W / 2 + 70, H - 90], fill=(214, 40, 48))
        for k in range(9):
            y = 90 + k * 60
            d.line([(W / 2 + 50, y), (W / 2 + (110 if k % 2 == 0 else 80), y)], fill=(70, 70, 80), width=8)
    return _tex("therm_hot" if hot else "therm_cool", (360, 900), d_)


def ticket_tex(seed):
    rr = random.Random(seed)

    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(250, 246, 232))
        d.rectangle([0, 0, W, 40], fill=(214, 60, 66))
        for k in range(6):
            y = 80 + k * 52
            d.line([(24, y), (24 + rr.randint(90, W - 60), y)], fill=(90, 90, 100), width=10)
    return _tex(f"ticket{seed}", (300, 420), d_)


def dfloor_tex():
    def d_(im, d):
        W, H = im.size
        for y in range(0, H, 56):
            for x in range(0, W, 56):
                c = (40, 52, 70) if ((x + y) // 56) % 2 else (236, 230, 216)
                d.rectangle([x, y, x + 55, y + 55], fill=c)
    return _tex("dfloor", (2240, 2240), d_)


def ceil_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(222, 224, 226))
        for k in range(0, W, 128):
            d.line([(k, 0), (k, H)], fill=(170, 174, 180), width=6)
            d.line([(0, k), (W, k)], fill=(170, 174, 180), width=6)
    return _tex("dceil", (1024, 1024), d_)


def steel(name="steel", col="#c9cfd6", rough=0.28):
    return M(name, col, metal=0.9, rough=rough)


def tube(points, r=0.03, material=None, name="tube"):
    """A smooth tube through a list of (x, y, z) points."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 4
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for k, p in enumerate(points):
        sp.points[k].co = (p[0], p[1], p[2], 1)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    if material:
        ob.data.materials.append(material)
    return ob


def along(points, t):
    """Point at fraction t (0..1) of a polyline's length."""
    seg = [math.dist(points[k], points[k + 1]) for k in range(len(points) - 1)]
    L = sum(seg) * (t % 1.0)
    for k, s in enumerate(seg):
        if L <= s or k == len(seg) - 1:
            f = 0 if s == 0 else min(1.0, L / s)
            a, b = points[k], points[k + 1]
            return tuple(a[i] + (b[i] - a[i]) * f for i in range(3))
        L -= s


def leftovers(x, y, z):
    """Turkey on a platter, two pies, milk bottles and jars on fridge shelves around (x, y, z)."""
    lathe([(0.0, 0.0), (0.24, 0.0), (0.27, 0.025), (0.0, 0.025)], loc=(x - 0.25, y, z), material=M("platter", "#f4f1ea", rough=0.25))
    sphere(0.15, (x - 0.25, y, z + 0.11), scale=(1.25, 1, 0.75), material=M("turkey", "#b8662c", rough=0.35, coat=0.6), seg=24)
    for s in (-1, 1):
        cylinder(0.025, 0.14, (x - 0.25 + s * 0.12, y - 0.08, z + 0.14), rot=(0, 90 * s - 30 * s, 0),
                 material=M("turkey", "#b8662c"))
        sphere(0.03, (x - 0.25 + s * 0.19, y - 0.08, z + 0.18), material=M("frill", "#f4f1ea"), seg=10)
    for k, col in enumerate(("#c8463a", "#e0a032")):
        lathe([(0.0, 0.0), (0.12, 0.0), (0.14, 0.05), (0.0, 0.05)], loc=(x + 0.22 + k * 0.08, y + 0.05 - k * 0.12, z + 0.0 + k * 0.05),
              material=M("pie" + col, col, rough=0.5, noise_bump=0.2))
    for k in range(3):
        lathe([(0.0, 0.0), (0.045, 0.0), (0.045, 0.14), (0.02, 0.2), (0.0, 0.2)], loc=(x - 0.3 + k * 0.1, y + 0.05, z + 0.44),
              material=M("milk", "#fbfbfb", rough=0.2, coat=0.6))
    for k, col in enumerate(("#3f9f55", "#e2313b", "#ffcf3a", "#8a4ec8")):
        cylinder(0.045, 0.1, (x + 0.08 + k * 0.1, y, z + 0.49), material=M("jar" + col, col, rough=0.25, coat=0.5))


def fridge(x=2.2, y=2.55, open_l=0.0, open_r=0.0, name="fr"):
    """A tall two-door reach-in fridge facing -Y. Body 1.4 x 0.8 x 2.05 at (x, y). Returns (left hinge, right hinge)
    empties: rotate their Z to swing the doors open (deg; left opens with +, right with -). Interior lit cold blue."""
    body = steel("frsteel", "#d4d9df", 0.3)
    W, D, Hh = 1.4, 0.8, 2.05
    box((W, 0.05, Hh), (x, y + D / 2, Hh / 2), material=body, bevel=0.01, name=name + "_back")
    for sx in (-1, 1):
        box((0.05, D, Hh), (x + sx * (W / 2 - 0.025), y, Hh / 2), material=body, bevel=0.01, name=name + "_side")
    box((W, D, 0.06), (x, y, Hh - 0.03), material=body, bevel=0.01, name=name + "_top")
    box((W, D, 0.14), (x, y, 0.07), material=M("frkick", "#30343c", metal=0.5, rough=0.4), bevel=0.01, name=name + "_kick")
    inner = M("frinner", "#eaf4fb", rough=0.4, emit="#d8ecff", emit_strength=0.25)
    box((W - 0.1, 0.02, Hh - 0.2), (x, y + D / 2 - 0.04, Hh / 2 + 0.03), material=inner, bevel=0, name=name + "_in")
    gl = M("frshelf", "#ffffff", transmission=1.0, rough=0.05, alpha=0.35)
    for k, z in enumerate((0.55, 1.0, 1.45)):
        box((W - 0.12, D - 0.12, 0.015), (x, y + 0.02, z), material=gl, bevel=0.002, name=f"{name}_sh{k}")
    leftovers(x, y + 0.02, 1.015)
    for k in range(4):
        lathe([(0.0, 0.0), (0.05, 0.0), (0.05, 0.16), (0.02, 0.24), (0.0, 0.24)], loc=(x - 0.45 + k * 0.13, y + 0.05, 0.565),
              material=M("bottle" + str(k % 2), ["#3f9f55", "#e8e2cc"][k % 2], rough=0.15, coat=0.6, transmission=0.4))
    area_light((x, y - 0.1, Hh - 0.18), (x, y, 0.8), 70, 0.8, "#cfe8ff", name + "_inlight")
    hinges = []
    for side, ang in ((-1, open_l), (1, open_r)):
        hx = x + side * (W / 2 - 0.01)
        h = empty((hx, y - D / 2 - 0.02, 0), name=f"{name}_hinge{'L' if side < 0 else 'R'}")
        dw = W / 2 - 0.02
        door = box((dw, 0.07, Hh - 0.18), (hx - side * dw / 2, y - D / 2 - 0.05, Hh / 2 + 0.06), material=body, bevel=0.012,
                   name=f"{name}_door{'L' if side < 0 else 'R'}")
        hd = box((0.035, 0.05, 0.6), (hx - side * (dw - 0.08), y - D / 2 - 0.12, 1.2), material=steel("frhandle", "#9aa2ab", 0.2),
                 bevel=0.01, name=f"{name}_handle")
        win = plane(dw - 0.2, 0.5, (hx - side * dw / 2, y - D / 2 - 0.088, 1.62), rot=(90, 0, 0),
                    material=M("frlabel", "#3a5a8a", rough=0.4), name=f"{name}_lab")
        mags = []
        for k, col in enumerate(("#e2313b", "#ffcf3a", "#3f8fe0")):
            mags.append(box((0.1, 0.012, 0.08), (hx - side * (0.18 + 0.12 * k), y - D / 2 - 0.092, 1.25 - 0.13 * k),
                            material=M("mag" + col, col, rough=0.5), bevel=0.003))
        mags.append(plane(0.17, 0.24, (hx - side * 0.3, y - D / 2 - 0.09, 0.95), rot=(90, 0, side * 5),
                          material=M(f"tkd{side}", "#ffffff", rough=0.7, image=ticket_tex(10 + side))))
        for o in [door, hd, win] + mags:
            o.parent = h
            o.location = (o.location[0] - h.location[0], o.location[1] - h.location[1], o.location[2])
        h.rotation_euler = (0, 0, math.radians(-ang))
        hinges.append(h)
    return hinges


def grill_line(x0=-3.0, x1=0.9, y=2.95):
    """Steel prep line on the back wall: a flat-top grill glowing hot, burgers, a hood, pots."""
    st = steel()
    box((x1 - x0, 0.75, 0.9), (0.5 * (x0 + x1), y, 0.45), material=st, bevel=0.01, name="line")
    box((x1 - x0 + 0.04, 0.8, 0.04), (0.5 * (x0 + x1), y, 0.92), material=steel("ltop", "#dfe4e9", 0.18), bevel=0.005)
    gx = x0 + 0.85
    box((1.3, 0.62, 0.03), (gx, y, 0.945), material=M("grill", "#2a2a2e", metal=0.7, rough=0.35, emit="#ff5a1a", emit_strength=0.35), bevel=0.003, name="grill")
    for k in range(5):
        cylinder(0.075, 0.03, (gx - 0.45 + k * 0.22, y - 0.05 + (k % 2) * 0.12, 0.975), material=M("patty", "#6a3a22", rough=0.6, noise_bump=0.4))
    # hood
    box((1.9, 0.9, 0.5), (gx + 0.15, y + 0.05, 2.45), material=st, bevel=0.02, name="hood")
    plane(1.8, 0.8, (gx + 0.15, y + 0.05, 2.19), rot=(180, 0, 0), material=M("hoodglow", "#ffd9a0", emit="#ffcf8a", emit_strength=1.6))
    area_light((gx, y - 0.1, 2.1), (gx, y, 0.9), 220, 1.4, "#ffb070", "grill_glow")
    # pots on the right half of the line
    for k, (px, r, hgt) in enumerate(((x1 - 1.4, 0.2, 0.32), (x1 - 0.8, 0.16, 0.26), (x1 - 0.35, 0.13, 0.2))):
        cylinder(r, hgt, (px, y - 0.05, 0.94 + hgt / 2), material=steel("pot", "#b8bec6", 0.22))
        torus(r, 0.012, (px, y - 0.05, 0.94 + hgt), material=steel("pot", "#b8bec6", 0.22))
    # ticket rail with order tickets
    box((2.2, 0.05, 0.04), (0.3, 3.38, 1.75), material=steel("rail2", "#aab2ba", 0.2))
    for k in range(6):
        plane(0.17, 0.24, (-0.6 + k * 0.33, 3.34, 1.6), rot=(90, 0, (k % 3 - 1) * 4), material=M(f"tk{k}", "#ffffff", rough=0.7, image=ticket_tex(k)))


def diner(night=False, hdri=0.35, open_l=0.0, open_r=0.0):
    """BLUE PLATE back kitchen. x -3.6..3.6, y -4.4..3.5, ceiling 3.0. Grill line along the back wall (x -3.0..0.9,
    y 2.95, top z 0.94); fridge at (2.2, 2.55) doors at y ~2.1; wall thermometer at (-3.48, 0.6, 1.7) on the left wall;
    open floor for people: x -2.4..2.6, y -3.0..1.4. Returns the fridge door hinges."""
    world_hdri("studio", hdri, backdrop=None)
    world_color("#eef3f6", 0.4)
    plane(7.4, 8.2, (0, -0.45, 0), material=M("dfloor", "#ffffff", rough=0.35, coat=0.3, image=dfloor_tex()), name="floor")
    tile = M("dtile", "#ffffff", rough=0.3, coat=0.4, image=tile_tex())
    wall = M("dwall", "#f4ecda", rough=0.85)
    box((7.4, 0.2, 3.0), (0, 3.55, 1.5), material=wall, bevel=0, name="wall_b")
    plane(7.2, 1.3, (0, 3.44, 1.45), rot=(90, 0, 0), material=tile, name="splash")
    box((0.2, 8.2, 3.0), (-3.7, -0.45, 1.5), material=M("dwall2", "#9fd0c8", rough=0.85), bevel=0, name="wall_l")
    box((0.2, 8.2, 3.0), (3.7, -0.45, 1.5), material=M("dwall2", "#9fd0c8", rough=0.85), bevel=0, name="wall_r")
    box((7.4, 0.2, 3.0), (0, -4.55, 1.5), material=wall, bevel=0, name="wall_f")
    plane(7.4, 8.2, (0, -0.45, 3.0), rot=(180, 0, 0), material=M("dceil", "#dfe3e6", rough=0.9, image=ceil_tex()))
    for py in (-2.6, -0.6, 1.4):
        for px in (-1.6, 1.6):
            box((1.3, 0.3, 0.04), (px, py, 2.97), material=M("fluo", "#ffffff", emit="#f4fbff", emit_strength=2.0), bevel=0.005)
    box((7.2, 0.06, 0.18), (0, 3.44, 2.2), material=M("dstripe", "#e2313b", rough=0.5), bevel=0)
    plane(2.0, 0.5, (0.3, 3.44, 2.7), rot=(90, 0, 0), material=emit_image("dinersign", dinersign_tex(), 0.8), name="sign")
    grill_line()
    hinges = fridge(open_l=open_l, open_r=open_r)
    # wall thermometer on the left wall, facing +X
    plane(0.36, 0.9, (-3.58, 0.6, 1.75), rot=(90, 0, -90), material=M("therm", "#ffffff", rough=0.4, image=therm_tex(True)), name="therm")
    # a second thermometer on the tile between the line and the fridge (the shots raise its red column)
    box((0.3, 0.05, 0.8), (1.2, 3.42, 1.75), material=M("thbody", "#f4f1ea", rough=0.4), bevel=0.03, name="th2")
    box((0.07, 0.02, 0.58), (1.2, 3.39, 1.8), material=M("thglass", "#dde2e6", rough=0.3), bevel=0.01, name="th2g")
    sphere(0.06, (1.2, 3.38, 1.47), material=M("thred", "#d62830", rough=0.3, emit="#ff2030", emit_strength=0.4), seg=16)
    col = box((0.045, 0.02, 0.5), (1.2, 3.375, 1.5), material=M("thred", "#d62830"), bevel=0.005, name="th2col")
    col.data.vertices.foreach_set("co", [v for vv in col.data.vertices for v in (vv.co.x, vv.co.y, vv.co.z + 0.25)])
    col.data.update()
    col.location.z = 1.5
    col.scale.z = 0.5
    # prep table in the middle-left with a cutting board and a leftover pie
    box((1.4, 0.7, 0.05), (-1.7, 0.9, 0.9), material=steel("ptop", "#dfe4e9", 0.2), bevel=0.005, name="prep")
    for sx in (-0.62, 0.62):
        for sy in (-0.28, 0.28):
            cylinder(0.025, 0.88, (-1.7 + sx, 0.9 + sy, 0.44), material=steel())
    box((1.3, 0.6, 0.02), (-1.7, 0.9, 0.3), material=steel(), bevel=0.003)
    box((0.5, 0.32, 0.03), (-1.9, 0.9, 0.94), material=wood("#d8a46a", "#b07a44", name="board", scale=3.0), bevel=0.01)
    lathe([(0.0, 0.0), (0.16, 0.0), (0.18, 0.06), (0.0, 0.06)], loc=(-1.35, 0.95, 0.925), material=M("pie#e0a032", "#e0a032", rough=0.5, noise_bump=0.2))
    # shelves of plates and bowls on the right wall
    for k in range(2):
        box((0.35, 1.6, 0.04), (3.42, 0.3, 1.4 + k * 0.5), material=steel(), bevel=0.005)
        for j in range(6):
            cylinder(0.12, 0.08, (3.42, -0.35 + j * 0.26, 1.46 + k * 0.5), material=M("dish", "#f4f1ea", rough=0.25, coat=0.5))
    tree((-3.0, -2.6, 0), h=1.4, seed=7)
    string_lights(-3.4, 1.0, 3.42, 2.95, sag=0.15, n=22)
    # warm hot-kitchen lighting
    area_light((-0.5, -0.8, 2.9), (0, 1.5, 0.4), 640, 5.0, "#ffe6c8", "top")
    area_light((2.6, -4.0, 2.2), (0, 1.5, 1.0), 300, 4.0, "#e4ecff", "fill")
    area_light((-3.0, 1.8, 2.2), (-1.5, 2.6, 1.0), 160, 2.0, "#ffc890", "warm")
    return hinges


def loop_points():
    """The refrigerant loop in the cutaway fridge (box x -1..1, y -0.6..0.6, z 0..2.6; back panel at y 0.66):
    expansion -> evaporator (inside, top back) -> down to the compressor (bottom back, outside) -> condenser zig-zag on the
    back -> back to the expansion tube. Returns (evaporator part, compressor part, condenser part) point lists."""
    evap = []
    for k in range(7):
        z = 2.35 - k * 0.11
        xs = (-0.8, 0.8) if k % 2 == 0 else (0.8, -0.8)
        evap += [(xs[0], 0.48, z), (xs[1], 0.48, z)]
    comp = [(-0.8, 0.48, 1.69), (-0.8, 0.62, 1.6), (-0.85, 0.85, 1.2), (-0.6, 0.95, 0.35), (-0.3, 0.95, 0.25)]
    cond = [(0.1, 0.95, 0.3)]
    for k in range(9):
        z = 0.45 + k * 0.22
        xs = (0.85, -0.85) if k % 2 == 0 else (-0.85, 0.85)
        cond += [(xs[0], 0.78, z), (xs[1], 0.78, z)]
    cond += [(0.9, 0.78, 2.5), (0.9, 0.6, 2.4), (0.8, 0.48, 2.35)]
    return evap, comp, cond


def cutaway(hot=1.0):
    """The mechanism stage: a navy studio with a giant cut-open fridge at the origin facing -Y, its right side and front
    removed so the shelves, the icy evaporator, the compressor and the glowing condenser on the back read. Open floor
    for Ved: x -2.6..-1.3 or 1.4..2.6, y -2.0..-0.4."""
    world_color("#2b4c8e", 0.35)
    plane(14, 14, (0, 2, 0), material=M("cfloor", "#2c3f6a", rough=0.5, coat=0.3), name="floor")
    box((14, 0.2, 7), (0, 5.0, 3.5), material=M("cwall", "#33508c", rough=0.8), bevel=0, name="wall_b")
    for sx in (-1, 1):
        box((0.2, 14, 7), (sx * 6.5, 0, 3.5), material=M("cwall", "#33508c"), bevel=0)
    box((14, 0.2, 7), (0, -6.5, 3.5), material=M("cwall", "#33508c"), bevel=0)
    plane(14, 14, (0, 0, 7.0), rot=(180, 0, 0), material=M("cceil", "#22365e"))
    # grid lines on the floor (blueprint hint)
    gm = M("cgrid", "#6f9ae0", emit="#6f9ae0", emit_strength=0.4)
    for k in range(-6, 7):
        box((0.012, 12, 0.002), (k * 0.6, 1.5, 0.001), material=gm, bevel=0)
        box((8, 0.012, 0.002), (0, k * 0.6 + 1.5, 0.001), material=gm, bevel=0)
    shell = M("cshell", "#f1f4f7", rough=0.3, coat=0.4)
    edge = M("cedge", "#e2313b", rough=0.4)
    box((2.1, 0.08, 2.7), (0, 0.66, 1.35), material=M("cbackp", "#5a6270", rough=0.45, metal=0.3), bevel=0.01, name="back")
    box((0.08, 1.32, 2.7), (-1.03, 0, 1.35), material=shell, bevel=0.01, name="side_l")
    box((2.1, 1.32, 0.08), (0, 0, 2.66), material=shell, bevel=0.01, name="top")
    box((2.1, 1.32, 0.14), (0, 0, 0.07), material=M("ckick", "#30343c", metal=0.5), bevel=0.01, name="kick")
    # cut edges painted red (cutaway convention)
    for (sz, loc) in (((0.05, 1.34, 0.05), (1.05, 0, 2.68)), ((0.05, 1.34, 0.05), (1.05, 0, 0.14)),
                      ((0.05, 0.05, 2.6), (1.05, -0.65, 1.38)), ((0.05, 0.05, 2.6), (1.05, 0.65, 1.38)),
                      ((2.1, 0.05, 0.05), (0, -0.67, 2.68)), ((0.05, 0.05, 2.6), (-1.05, -0.67, 1.38))):
        box(sz, loc, material=edge, bevel=0, name="cutedge")
    inner = M("cinner", "#dff0ff", rough=0.4, emit="#cfe6ff", emit_strength=0.3)
    plane(1.95, 2.45, (0, 0.6, 1.35), rot=(90, 0, 0), material=inner)
    gl = M("frshelf", "#ffffff", transmission=1.0, rough=0.05, alpha=0.35)
    for z in (0.6, 1.05, 1.5):
        box((1.95, 1.1, 0.02), (0, 0.0, z), material=gl, bevel=0.002)
    leftovers(0.05, -0.1, 1.07)
    lathe([(0.0, 0.0), (0.16, 0.0), (0.18, 0.06), (0.0, 0.06)], loc=(-0.4, -0.15, 0.62), material=M("pie#c8463a", "#c8463a", rough=0.5, noise_bump=0.2))
    for k in range(3):
        lathe([(0.0, 0.0), (0.06, 0.0), (0.06, 0.2), (0.025, 0.3), (0.0, 0.3)], loc=(0.25 + k * 0.17, -0.1, 0.62),
              material=M("bottle" + str(k % 2), ["#3f9f55", "#e8e2cc"][k % 2], rough=0.15, coat=0.6))
    evap, comp, cond = loop_points()
    icy = M("icy", "#8fd4ff", metal=0.3, rough=0.15, emit="#3fb0ff", emit_strength=3.0)
    hotm = M("hotcoil", "#ff8a3a", metal=0.5, rough=0.25, emit="#ff5a1a", emit_strength=2.2 * hot)
    tube(evap, 0.026, icy, "evap")
    tube(comp, 0.03, M("ptube", "#c98a4e", metal=0.9, rough=0.25), "suction")
    tube(cond, 0.028, hotm, "cond")
    tube([cond[-1], (0.95, 0.4, 2.3)], 0.012, M("ptube", "#c98a4e"), "cap")
    # frost on the evaporator
    for k in range(40):
        p = along(evap, k / 40)
        sphere(0.035, (p[0], p[1] - 0.02, p[2]), material=M("frost", "#ffffff", rough=0.7, emit="#e8f6ff", emit_strength=0.4), seg=8)
    # compressor (black dome) behind, at the bottom
    lathe([(0.0, 0.0), (0.26, 0.0), (0.28, 0.25), (0.2, 0.42), (0.0, 0.46)], loc=(-0.05, 0.95, 0.0),
          material=M("comp", "#1d2128", metal=0.4, rough=0.35, coat=0.4), name="compressor")
    # warm glow behind the back (heat)
    area_light((0, 1.8, 1.4), (0, 0.8, 1.4), 110 * hot, 2.5, "#ff7a30", "heat")
    area_light((0, -0.5, 2.2), (0, 0.3, 1.6), 90, 1.4, "#9fd8ff", "coldglow")
    area_light((-3.2, -3.6, 4.2), (0, 0, 1.2), 900, 5.0, "#fff1dc", "key")
    area_light((3.6, -2.4, 2.6), (0, 0, 1.2), 300, 4.0, "#bcd4ff", "fill")
    area_light((2.6, 3.4, 3.4), (0, 0.6, 1.4), 380, 3.0, "#6fb6ff", "rim")
