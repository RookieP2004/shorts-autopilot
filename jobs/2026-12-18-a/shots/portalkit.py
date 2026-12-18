# Shared builder for 2026-12-18-a ("Could a wardrobe really be a portal?"): Ved's antique shop (a big old wardrobe with
# doors that open onto cold white light, a grandfather clock, a wall of old clocks, a gramophone, a globe, lamps, a rug,
# a snowy window), a snowy pine forest with the same wardrobe standing in it, a wormhole made of glowing rings in a navy
# starfield, and a lab bench with two metal plates under a glass bell jar (the Casimir effect). Every design is our own
# original art (no film or book imagery). Exec'd by the shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD

_KDIR = os.path.join(ROOT, "jobs/2026-12-18-a/assets")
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


def _tex(name, size, draw, bg=(20, 24, 40)):
    p = os.path.join(_KDIR, f"tex_{name}.png")
    if os.path.exists(p):
        return p
    os.makedirs(_KDIR, exist_ok=True)
    im = _PI.new("RGB", size, bg)
    draw(im, _PD.Draw(im))
    im.save(p)
    return p


def rug_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(140, 36, 42))
        d.rectangle([30, 30, W - 30, H - 30], outline=(226, 170, 80), width=18)
        d.rectangle([80, 80, W - 80, H - 80], outline=(40, 52, 96), width=26)
        cx, cy = W / 2, H / 2
        for r, col in ((260, (226, 170, 80)), (190, (40, 52, 96)), (120, (226, 170, 80)), (60, (140, 36, 42))):
            d.polygon([(cx, cy - r), (cx + r * 1.3, cy), (cx, cy + r), (cx - r * 1.3, cy)], fill=col)
        for k in range(12):
            x = 130 + k * (W - 260) / 11
            d.ellipse([x - 14, 120, x + 14, 148], fill=(226, 170, 80))
            d.ellipse([x - 14, H - 148, x + 14, H - 120], fill=(226, 170, 80))
    return _tex("rug", (1024, 700), d_)


def face_tex(i):
    """A clock face (no brand): cream dial, 12 ticks, two hands at a different time each."""
    def d_(im, d):
        W, H = im.size
        cx, cy, r = W / 2, H / 2, W / 2 - 6
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(246, 236, 210))
        for k in range(12):
            a = math.radians(k * 30)
            L = 40 if k % 3 == 0 else 22
            d.line([(cx + (r - 14) * math.sin(a), cy - (r - 14) * math.cos(a)),
                    (cx + (r - 14 - L) * math.sin(a), cy - (r - 14 - L) * math.cos(a))], fill=(40, 34, 30), width=10 if k % 3 == 0 else 6)
        hh, mm = (10 + i * 3) % 12, (10 + i * 17) % 60
        for ang, L, w in ((hh * 30 + mm * 0.5, r * 0.5, 14), (mm * 6, r * 0.78, 9)):
            a = math.radians(ang)
            d.line([(cx, cy), (cx + L * math.sin(a), cy - L * math.cos(a))], fill=(30, 26, 24), width=w)
        d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(176, 120, 40))
    return _tex(f"face{i % 6}", (400, 400), d_)


def face_mat(i):
    return M(f"face{i % 6}", "#ffffff", rough=0.4, coat=0.4, image=face_tex(i))


def disc(r, loc, rot, material, name=None):
    """A flat round face (an n-gon with planar UVs, so a clock texture maps cleanly); its normal is +Z before `rot`."""
    import bmesh
    me = bpy.data.meshes.new(name or "disc")
    bm = bmesh.new()
    vs = [bm.verts.new((r * math.cos(2 * math.pi * k / 64), r * math.sin(2 * math.pi * k / 64), 0)) for k in range(64)]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new("UVMap")
    for lp in f.loops:
        lp[uv].uv = (lp.vert.co.x / (2 * r) + 0.5, lp.vert.co.y / (2 * r) + 0.5)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name or "disc", me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    o.data.materials.append(material)
    return o


def wall_clock(loc, r=0.2, i=0, body="#5e3a20", rim="#c9a24a"):
    x, y, z = loc
    cylinder(r * 1.12, 0.06, (x, y, z), (90, 0, 0), material=M("cb" + body, body, rough=0.4, coat=0.4), verts=48, bevel=0.01)
    torus(r * 1.03, r * 0.07, (x, y - 0.035, z), (90, 0, 0), material=M("crim", rim, metal=0.9, rough=0.25))
    disc(r, (x, y - 0.035, z), (90, 0, 0), face_mat(i))


def grandfather_clock(loc, i=2):
    x, y, z = loc
    wd = wood("#6e4224", "#47290f", name="gf_wood", scale=5.0, rough=0.35)
    box((0.6, 0.38, 0.5), (x, y, 0.25), material=wd, bevel=0.02)
    box((0.48, 0.32, 1.2), (x, y, 1.1), material=wd, bevel=0.02)
    box((0.64, 0.4, 0.62), (x, y, 2.0), material=wd, bevel=0.03)
    box((0.7, 0.44, 0.08), (x, y, 2.35), material=wd, bevel=0.02)
    disc(0.22, (x, y - 0.205, 2.02), (90, 0, 0), face_mat(i))
    torus(0.225, 0.016, (x, y - 0.21, 2.02), (90, 0, 0), material=M("crim", "#c9a24a", metal=0.9, rough=0.25))
    plane(0.3, 0.9, (x, y - 0.165, 1.1), (90, 0, 0), material=M("gfglass", "#1d1712", rough=0.1, coat=1.0))
    cylinder(0.008, 0.6, (x, y - 0.17, 1.25), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    disc(0.09, (x, y - 0.175, 0.9), (90, 0, 0), M("brass", "#d9a441", metal=1.0, rough=0.25))


def wardrobe(loc=(0, 0, 0), open_deg=0.0, glow=True, name="wd"):
    """The big old wardrobe, front facing -Y. Body 1.4 wide x 0.7 deep x 2.3 tall; z = floor. Doors hinge on the outer
    edges; open_deg swings both. Returns (body, left pivot, right pivot, light) so shots can animate the doors."""
    x, y, z = loc
    wd = wood("#5a3218", "#341a0a", name="wd_wood", scale=4.0, rough=0.3)
    dk = M("wd_dark", "#2a1a10", rough=0.6)
    W, D, H = 1.4, 0.7, 2.3
    body = box((W, D, 0.12), (x, y, z + 0.06), material=wd, bevel=0.02, name=name)
    box((0.06, D, H), (x - W / 2 + 0.03, y, z + H / 2), material=wd, bevel=0.01)
    box((0.06, D, H), (x + W / 2 - 0.03, y, z + H / 2), material=wd, bevel=0.01)
    box((W, 0.05, H), (x, y + D / 2 - 0.025, z + H / 2), material=dk, bevel=0.0)
    box((W + 0.12, D + 0.1, 0.14), (x, y, z + H + 0.07), material=wd, bevel=0.03)
    box((W - 0.2, 0.06, 0.18), (x, y - D / 2, z + H + 0.2), material=wd, bevel=0.03)       # crown
    for fx in (-W / 2 + 0.08, W / 2 - 0.08):
        cylinder(0.07, 0.12, (x + fx, y - D / 2 + 0.1, z - 0.0), material=wd, bevel=0.01)
    box((W - 0.12, 0.04, 0.04), (x, y, z + H - 0.2), material=M("rail", "#b8902e", metal=0.9, rough=0.3))
    # coats on the rail (soft lumps in muted colours)
    crnd = random.Random(2)
    for k, col in enumerate(("#4a2a22", "#2e3846", "#efe8dc", "#5a4a38", "#6a2430", "#3a3a3a", "#2a3a2e", "#7a5a3a")):
        cx = x - 0.5 + k * 0.143
        a = crnd.uniform(-7, 7)
        cm = M("coat" + col, col, rough=0.95, noise_bump=1.2 if col == "#efe8dc" else 0.7)
        box((0.11, 0.5, 1.2), (cx, y + 0.02, z + H - 0.86), (0, a, 0), material=cm, bevel=0.05)
        sphere(0.1, (cx, y + 0.02, z + H - 0.3), scale=(0.7, 2.4, 0.6), material=cm, seg=16)
        torus(0.05, 0.006, (cx, y + 0.02, z + H - 0.16), (0, 90, 0), material=M("rail", "#b8902e", metal=0.9, rough=0.3))
    lt = None
    if glow:
        plane(W - 0.14, H - 0.4, (x, y + D / 2 - 0.06, z + 1.1), (90, 0, 0),
              material=M("snowlight", "#eaf4ff", emit="#dcecff", emit_strength=2.6), name="portal_glow")
        d = bpy.data.lights.new("portal_light", "AREA")
        d.energy, d.size = 260, 1.2
        d.color = (0.86, 0.93, 1.0)
        lt = bpy.data.objects.new("portal_light", d)
        bpy.context.scene.collection.objects.link(lt)
        lt.location = (x, y - 0.1, z + 1.2)
        lt.rotation_euler = (math.radians(90), 0, 0)
    pivots = []
    for side in (-1, 1):
        hx = x + side * (W / 2 - 0.01)
        pv = empty((hx, y - D / 2 - 0.02, z), name=f"{name}_hinge{side}")
        dw = W / 2 - 0.02
        door = box((dw, 0.05, H - 0.16), (0, 0, 0), material=wd, bevel=0.015, name=f"{name}_door{side}")
        door.parent = pv
        door.location = (-side * dw / 2, 0, (H - 0.16) / 2 + 0.12)
        for py in (0.55, 1.5):                                      # raised panels
            p = box((dw - 0.18, 0.03, 0.7), (0, 0, 0), material=wood("#8a5a30", "#5a3418", name="wd_panel", scale=4.0), bevel=0.02)
            p.parent = pv
            p.location = (-side * dw / 2, -0.035, py + 0.12)
        kn = sphere(0.035, (0, 0, 0), material=M("brass", "#d9a441", metal=1.0, rough=0.25), seg=16)
        kn.parent = pv
        kn.location = (-side * (dw - 0.09), -0.06, 1.2)
        pv.rotation_euler = (0, 0, math.radians(side * open_deg))
        pivots.append(pv)
    return body, pivots[0], pivots[1], lt


def lamp(loc, h=1.5, shade="#e8b04a"):
    x, y, z = loc
    cylinder(0.16, 0.03, (x, y, z + 0.015), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    cylinder(0.015, h, (x, y, z + h / 2), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    lathe([(0.0, 0.0), (0.26, 0.0), (0.16, 0.26), (0.0, 0.26)], loc=(x, y, z + h - 0.12),
          material=M("shade" + shade, shade, rough=0.6, emit=shade, emit_strength=1.2))
    sphere(0.05, (x, y, z + h - 0.06), material=M("bulb", "#fff4d0", emit="#fff1c8", emit_strength=10), seg=12)


def gramophone(loc):
    x, y, z = loc
    box((0.4, 0.4, 0.22), (x, y, z + 0.11), material=wood("#6e4224", "#47290f", name="gr_wood"), bevel=0.02)
    cylinder(0.17, 0.02, (x, y, z + 0.23), material=M("vinyl", "#151515", rough=0.25, coat=0.8))
    cylinder(0.012, 0.3, (x + 0.12, y + 0.1, z + 0.38), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    horn = lathe([(0.02, 0.0), (0.05, 0.2), (0.14, 0.38), (0.3, 0.5), (0.29, 0.51), (0.13, 0.39), (0.04, 0.2), (0.01, 0.0)],
                 loc=(x + 0.12, y + 0.1, z + 0.5), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    horn.rotation_euler = (math.radians(-55), 0, math.radians(-25))


def globe(loc):
    x, y, z = loc
    cylinder(0.12, 0.03, (x, y, z + 0.015), material=wood("#6e4224", "#47290f", name="gr_wood"))
    cylinder(0.012, 0.25, (x, y, z + 0.14), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    sphere(0.2, (x, y, z + 0.45), material=M("globe", "#4a8aa8", rough=0.35, coat=0.6, noise_bump=0.8))
    torus(0.23, 0.01, (x, y, z + 0.45), (0, 66, 0), material=M("brass", "#d9a441", metal=1.0, rough=0.25))


def armchair(loc, rz=0, col="#2f6a54"):
    x, y, z = loc
    m = M("arm" + col, col, rough=0.8, noise_bump=0.3)
    g = []
    g.append(box((0.8, 0.75, 0.35), (0, 0, 0.3), material=m, bevel=0.08))
    g.append(box((0.8, 0.18, 0.75), (0, 0.3, 0.75), material=m, bevel=0.08))
    for sx in (-0.36, 0.36):
        g.append(box((0.14, 0.7, 0.3), (sx, 0, 0.55), material=m, bevel=0.06))
    e = group(g, "armchair", (0, 0, 0))
    e.location = (x, y, z)
    e.rotation_euler = (0, 0, math.radians(rz))
    return e


def crate(loc, s=0.45, rz=0):
    box((s, s, s), (loc[0], loc[1], loc[2] + s / 2), (0, 0, rz), material=wood("#b88452", "#8a5a34", name="crate"), bevel=0.01)


# ------------------------------------------------------------------ sets
def shop(hdri=0.3, open_deg=0.0, glow=True):
    """Ved's antique shop. x -3.5..3.5, y -5..3.5, ceiling 3.2. Wardrobe centre (-0.5, 2.7) on the back wall, front at
    y 2.35; grandfather clock (1.4, 3.1); clock wall on the right wall (x 3.45, y 0..2.6, z 1.2..2.6); gramophone table
    (2.4, -0.8); globe (-2.6, 1.6); armchair (-2.4, -1.0). Open floor for people: x -2.0..2.0, y -3.5..1.8."""
    world_hdri("studio", hdri, backdrop=None)
    world_color("#f0e2cc", 0.35)
    plane(7.2, 8.8, (0, -0.7, 0), material=wood("#9a6238", "#6a3e1e", name="shop_floor", scale=3.0, rough=0.3), name="floor")
    wall = M("shop_wall", "#3f5e58", rough=0.85)
    wall2 = M("shop_wall2", "#e9d8b8", rough=0.85)
    box((7.2, 0.2, 3.2), (0, 3.55, 1.6), material=wall, bevel=0, name="wall_b")
    box((0.2, 8.8, 3.2), (-3.6, -0.7, 1.6), material=wall2, bevel=0, name="wall_l")
    box((0.2, 8.8, 3.2), (3.6, -0.7, 1.6), material=wall2, bevel=0, name="wall_r")
    box((7.2, 0.2, 3.2), (0, -5.1, 1.6), material=wall2, bevel=0, name="wall_f")
    plane(7.2, 8.8, (0, -0.7, 3.2), rot=(180, 0, 0), material=M("shop_ceil", "#f2e8d6", rough=0.9))
    pnl = wood("#7a4a26", "#4a2a12", name="wains", scale=4.0, rough=0.4)
    box((7.0, 0.05, 1.0), (0, 3.43, 0.5), material=pnl, bevel=0.01)
    for wx in (-3.48, 3.48):
        box((0.05, 8.6, 1.0), (wx, -0.7, 0.5), material=pnl, bevel=0.01)
    for by in (-4.2, -2.6, -1.0, 0.6, 2.2):
        box((7.0, 0.16, 0.2), (0, by, 3.1), material=pnl, bevel=0.01)
    plane(4.2, 2.8, (-0.4, -0.2, 0.006), material=M("rug", "#ffffff", rough=0.9, image=rug_tex()), name="rug")
    wardrobe((-0.5, 2.7, 0), open_deg=open_deg, glow=glow)
    grandfather_clock((1.4, 3.15, 0), i=2)
    # clock wall (right wall, faces -X)
    rnd = random.Random(7)
    for k, (cy, cz, r) in enumerate(((0.2, 2.3, 0.2), (0.75, 1.9, 0.16), (1.3, 2.45, 0.22), (1.85, 1.75, 0.18),
                                     (2.4, 2.3, 0.15), (0.45, 1.45, 0.13), (1.55, 1.35, 0.12), (2.2, 1.35, 0.14))):
        body = ["#5e3a20", "#2f4a5e", "#7a2a2a", "#3a3a3a"][k % 4]
        x, y, z = 3.48, cy, cz
        cylinder(r * 1.12, 0.06, (x, y, z), (0, 90, 0), material=M("cb" + body, body, rough=0.4, coat=0.4), verts=48, bevel=0.01)
        torus(r * 1.03, r * 0.07, (x - 0.035, y, z), (0, 90, 0), material=M("crim", "#c9a24a", metal=0.9, rough=0.25))
        disc(r, (x - 0.035, y, z), (0, 90, 0), face_mat(k))
    # window on the left wall with snow
    box((0.12, 1.6, 1.7), (-3.55, -1.8, 1.7), material=M("wframe", "#f4f1ea", rough=0.4), bevel=0.02)
    plane(1.45, 1.55, (-3.48, -1.8, 1.7), rot=(90, 0, 90), material=M("wlight", "#e8f2ff", emit="#e2eeff", emit_strength=1.6), name="window")
    box((0.1, 0.04, 1.55), (-3.46, -1.8, 1.7), material=M("wframe", "#f4f1ea", rough=0.4), bevel=0.0)
    box((0.1, 1.45, 0.04), (-3.46, -1.8, 1.7), material=M("wframe", "#f4f1ea", rough=0.4), bevel=0.0)
    box((0.25, 1.6, 0.08), (-3.42, -1.8, 0.84), material=M("snow", "#ffffff", rough=0.8, noise_bump=0.4), bevel=0.03)
    area_light((-3.2, -1.8, 1.8), (0.5, -1.0, 0.6), 380, 1.6, "#e6f0ff", "win")
    # antiques
    box((0.9, 0.6, 0.06), (2.4, -0.8, 0.74), material=wood("#6e4224", "#47290f", name="tbl"), bevel=0.01)
    for dx in (-0.38, 0.38):
        for dy in (-0.24, 0.24):
            cylinder(0.025, 0.72, (2.4 + dx, -0.8 + dy, 0.36), material=wood("#6e4224", "#47290f", name="tbl"))
    gramophone((2.35, -0.8, 0.77))
    globe((-2.6, 1.6, 0.0))
    armchair((-2.4, -1.1, 0), rz=-35, col="#2f6a54")
    lamp((-2.0, 2.6, 0), 1.6)
    lamp((2.9, 2.6, 0), 1.45, shade="#d8584a")
    crate((2.6, 1.4, 0), 0.5, 10)
    crate((2.75, 1.45, 0.5), 0.36, -8)
    for k in range(5):                                                   # stack of old books on the crate
        box((0.26, 0.18, 0.045), (2.75, 1.45, 0.88 + 0.047 * k), (0, 0, k * 9 - 18),
            material=M("book" + str(k), ["#8a2a2a", "#2a4a6a", "#c9a24a", "#3a5a3a", "#6a3a5a"][k], rough=0.6), bevel=0.005)
    # back-wall shelves with vases and jars, framed paintings, a side table with a tea set
    for sx in (-2.4, 1.2):
        box((1.3, 0.28, 0.04), (sx + 0.4, 3.32, 1.85), material=pnl, bevel=0.005)
        for j in range(4):
            col = ["#2f6a8a", "#d8584a", "#e8b04a", "#f4f1ea"][(j + int(sx)) % 4]
            lathe([(0.0, 0.0), (0.06, 0.0), (0.09, 0.1), (0.04, 0.2), (0.05, 0.24), (0.0, 0.24)],
                  loc=(sx + 0.0 + j * 0.27, 3.3, 1.87), material=M("vase" + col, col, rough=0.25, coat=0.6))
    for fx, fz, fw, fh, col in ((-2.4, 2.45, 0.7, 0.5, "#c97a4a"), (0.8, 2.5, 0.5, 0.65, "#4a7a9a"), (2.3, 2.35, 0.6, 0.45, "#8a9a5a")):
        box((fw + 0.08, 0.04, fh + 0.08), (fx, 3.43, fz), material=M("frame", "#b8902e", metal=0.8, rough=0.3), bevel=0.01)
        plane(fw, fh, (fx, 3.405, fz), (90, 0, 0), material=M("canvas" + col, col, rough=0.8, noise_bump=0.6))
    box((0.6, 0.6, 0.05), (-1.9, 0.3, 0.62), material=wood("#6e4224", "#47290f", name="tbl"), bevel=0.01)
    cylinder(0.05, 0.6, (-1.9, 0.3, 0.3), material=wood("#6e4224", "#47290f", name="tbl"))
    cylinder(0.18, 0.03, (-1.9, 0.3, 0.015), material=wood("#6e4224", "#47290f", name="tbl"))
    lathe([(0.0, 0.0), (0.07, 0.0), (0.09, 0.08), (0.06, 0.16), (0.0, 0.17)], loc=(-1.95, 0.3, 0.645), material=M("teapot", "#f4f1ea", rough=0.2, coat=0.8))
    for k in range(2):
        cylinder(0.04, 0.05, (-1.75, 0.2 + k * 0.18, 0.67), material=M("teacup", "#f4f1ea", rough=0.2, coat=0.8))
    # brass chandelier
    cylinder(0.006, 0.5, (0.4, -1.0, 2.95), material=M("cord", "#111111"))
    torus(0.32, 0.02, (0.4, -1.0, 2.62), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    for k in range(6):
        a = k * math.pi / 3
        sphere(0.045, (0.4 + 0.32 * math.cos(a), -1.0 + 0.32 * math.sin(a), 2.68), material=M("pbulb", "#fff4d0", emit="#fff1c8", emit_strength=9), seg=12)
    # pendant lamps
    for px, py in ((-0.5, 0.6), (-1.4, -2.2)):
        cylinder(0.006, 0.7, (px, py, 2.85), material=M("cord", "#111111"))
        lathe([(0.0, 0.0), (0.24, 0.0), (0.12, 0.18), (0.02, 0.2), (0.0, 0.2)], loc=(px, py, 2.32),
              material=M("pshade", "#2f6a54", rough=0.35, coat=0.5))
        sphere(0.06, (px, py, 2.33), material=M("pbulb", "#fff4d0", emit="#fff1c8", emit_strength=9), seg=16)
    area_light((0.0, -0.5, 3.1), (0, 0.8, 0), 700, 5.5, "#fff0d8", "top")
    area_light((2.2, -4.4, 2.2), (0, 1.5, 1.0), 380, 4.0, "#e4ecff", "fill")
    area_light((-0.5, 1.2, 2.6), (-0.5, 2.6, 1.0), 180, 1.6, "#ffd9a0", "wdkey")


def pine(loc, h=3.0, seed=1):
    x, y, z = loc
    rnd = random.Random(seed)
    cylinder(0.09, 0.6, (x, y, z + 0.3), material=M("trunk", "#4a2e1a", rough=0.8))
    g = M("pine", "#1f5a3a", rough=0.75, noise_bump=0.6)
    s = M("snowcap", "#f6f9ff", rough=0.7, noise_bump=0.5)
    for k in range(4):
        r = h * 0.3 * (1 - k * 0.2)
        zz = z + 0.45 + k * h * 0.2
        cone(r, h * 0.36, (x, y, zz + h * 0.18), material=g)
        cone(r * 0.72, h * 0.18, (x, y, zz + h * 0.29 + 0.02), material=s)


def forest(hdri=0.25, wardrobe_at=(0.0, 2.2, 0.0), open_deg=95):
    """A snowy pine forest at blue dusk with the old wardrobe standing in the snow, doors open, warm shop light spilling
    out. Wardrobe front at y ~1.85. Open snow for people: x -2.0..2.0, y -3.0..1.2."""
    world_hdri("studio", hdri, backdrop=(0.34, 0.44, 0.74))
    snow = M("snowground", "#eef3fb", rough=0.75, noise_bump=0.25)
    plane(40, 40, (0, 8, 0), material=snow, name="floor")
    rnd = random.Random(5)
    for k in range(9):                                                  # soft drifts
        sphere(rnd.uniform(0.6, 1.2), (rnd.uniform(-5, 5), rnd.uniform(3, 12), -0.3), scale=(1.6, 1.0, 0.35), material=snow, seg=24)
    spots = [(-2.6, 4.0), (2.7, 3.6), (-1.4, 6.5), (1.6, 7.2), (-3.6, 8.5), (3.8, 8.0), (0.3, 10.5), (-2.4, 11.5),
             (2.4, 12.0), (-4.2, 5.4), (4.4, 5.0), (-0.9, 14.0), (1.2, 15.0), (-3.0, 15.5), (3.4, 15.0)]
    for k, (px, py) in enumerate(spots):
        pine((px, py, 0), h=rnd.uniform(2.8, 4.2), seed=k)
    wardrobe(wardrobe_at, open_deg=open_deg, glow=False)
    # warm shop light from inside the wardrobe
    wx, wy, wz = wardrobe_at
    plane(1.26, 1.9, (wx, wy + 0.29, wz + 1.1), (90, 0, 0), material=M("shoplight", "#ffb860", emit="#ffb058", emit_strength=3.0), name="shop_glow")
    area_light((wx, wy - 0.3, 1.3), (wx, wy - 3.0, 0.0), 320, 1.2, "#ffcf8a", "warm")
    for k in range(140):                                                # falling snow (frozen flakes)
        sphere(rnd.uniform(0.01, 0.02), (rnd.uniform(-3, 3), rnd.uniform(0.2, 9), rnd.uniform(0.3, 3.8)),
               material=M("flake", "#ffffff", emit="#ffffff", emit_strength=1.5), seg=8)
    area_light((-4.0, -3.0, 6.0), (0, 3, 0), 900, 6.0, "#bcd0ff", "moon")
    area_light((3.0, -5.0, 3.0), (0, 2, 1), 250, 5.0, "#dfe8ff", "fill")


def starfield(n=500, seed=3, R=30):
    rnd = random.Random(seed)
    sm = M("star", "#ffffff", emit="#ffffff", emit_strength=6)
    for k in range(n):
        a, b = rnd.uniform(0, 2 * math.pi), rnd.uniform(-1, 1)
        rr = R * rnd.uniform(0.8, 1.0)
        s = math.sqrt(1 - b * b)
        o = sphere(rnd.uniform(0.03, 0.08), (rr * s * math.cos(a), rr * s * math.sin(a), rr * b), material=sm, seg=6)
        o.visible_shadow = False


def wormhole(n=26, span=4.0, r0=0.45, a=0.42, lines=True):
    """A wormhole drawn as glowing rings: radius r0 + a*z^2 along Z (an hourglass). Returns [(ring, z, r)]."""
    rings = []
    for k in range(n):
        z = -span / 2 + span * k / (n - 1)
        r = r0 + a * z * z
        col = "#29b6ff" if k % 2 else "#7a4cff"
        t = torus(r, 0.018, (0, 0, z), material=M("ring" + col, col, emit=col, emit_strength=3.5), name=f"ring{k}")
        t.visible_shadow = False
        rings.append((t, z, r))
    for k in range(16 if lines else 0):                                  # long lines along the funnel
        ang = 2 * math.pi * k / 16
        pts = []
        for j in range(40):
            z = -span / 2 + span * j / 39
            r = r0 + a * z * z
            pts.append((r * math.cos(ang), r * math.sin(ang), z))
        cu = bpy.data.curves.new(f"wl{k}", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.008
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (p[0], p[1], p[2], 1)
        ob = bpy.data.objects.new(f"wl{k}", cu)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(M("wline", "#4fb6ff", emit="#4fb6ff", emit_strength=4))
        ob.visible_shadow = False
    return rings


def lab(hdri=0.3):
    """A small dark-teal physics lab: bench (top z 0.9, x -1.2..1.2, y 0..0.8), a glass bell jar at (0, 0.4) with two
    polished metal plates on a stand. Walls on every side. Returns (left plate, right plate)."""
    world_hdri("studio", hdri, backdrop=None)
    world_color("#1d2a38", 0.5)
    plane(8, 8, (0, 0, 0), material=M("labfloor", "#2a3440", rough=0.5), name="floor")
    wall = M("labwall", "#2c4a58", rough=0.85)
    box((8, 0.2, 3.4), (0, 2.6, 1.7), material=wall, bevel=0)
    box((0.2, 8, 3.4), (-3.2, 0, 1.7), material=wall, bevel=0)
    box((0.2, 8, 3.4), (3.2, 0, 1.7), material=wall, bevel=0)
    box((8, 0.2, 3.4), (0, -4, 1.7), material=wall, bevel=0)
    plane(8, 8, (0, 0, 3.4), rot=(180, 0, 0), material=M("labceil", "#24323c", rough=0.9))
    for gx in (-2.4, -1.2, 0.0, 1.2, 2.4):                                # tile seams on the back wall
        box((0.02, 0.02, 3.2), (gx, 2.49, 1.6), material=M("seam2", "#25414e"), bevel=0)
    box((2.6, 0.9, 0.06), (0, 0.4, 0.9), material=M("benchtop", "#e9e4d8", rough=0.3, coat=0.4), bevel=0.01)
    box((2.5, 0.8, 0.86), (0, 0.42, 0.43), material=M("benchcab", "#2f6a8a", rough=0.45, coat=0.3), bevel=0.01)
    cylinder(0.42, 0.04, (0, 0.4, 0.95), material=M("jarbase", "#30343c", metal=0.7, rough=0.3), verts=64)
    jar = lathe([(0.0, 0.0), (0.38, 0.0), (0.38, 0.55), (0.32, 0.7), (0.18, 0.78), (0.0, 0.8)], loc=(0, 0.4, 0.97),
                material=M("jarglass", "#eaf6ff", rough=0.0, alpha=0.05), name="jar")
    jar.visible_shadow = False
    sphere(0.05, (0, 0.4, 1.79), material=M("jarknob", "#30343c", metal=0.7, rough=0.3), seg=16)
    met = M("plate_metal", "#dfe6ee", metal=1.0, rough=0.22)
    rail = M("brass", "#d9a441", metal=1.0, rough=0.25)
    cylinder(0.012, 0.5, (0, 0.4, 1.0 + 0.25), (0, 90, 0), material=rail)
    for sx in (-0.22, 0.22):
        cylinder(0.02, 0.28, (sx, 0.4, 1.12), material=rail)
    pl = cylinder(0.2, 0.025, (-0.1, 0.4, 1.3), (0, 90, 0), material=met, verts=64, name="plateL")
    pr = cylinder(0.2, 0.025, (0.1, 0.4, 1.3), (0, 90, 0), material=met, verts=64, name="plateR")
    # gauges and a notebook on the bench
    cylinder(0.12, 0.05, (0.85, 0.35, 1.1), (90, 0, 0), material=M("gauge", "#30343c", metal=0.5, rough=0.3))
    disc(0.1, (0.85, 0.32, 1.1), (90, 0, 0), face_mat(1))
    box((0.3, 0.22, 0.02), (-0.8, 0.3, 0.94), (0, 0, 12), material=M("notebook", "#f6e7b0", rough=0.7), bevel=0.003)
    cylinder(0.008, 0.18, (-0.75, 0.28, 0.955), (0, 90, 30), material=M("pen", "#d8584a", rough=0.3))
    area_light((-1.4, -1.6, 2.4), (0, 0.4, 1.2), 520, 2.5, "#fff0dc", "key")
    area_light((1.8, -0.4, 1.8), (0, 0.4, 1.2), 300, 2.0, "#bfe0ff", "rim")
    area_light((0, 0.4, 3.2), (0, 0.4, 0.9), 260, 2.5, "#ffffff", "top")
    return pl, pr


def satellite(loc=(0, 0, 0)):
    x, y, z = loc
    box((0.5, 0.5, 0.6), (x, y, z), material=M("foil", "#d9a441", metal=1.0, rough=0.35, noise_bump=0.8), bevel=0.02)
    for sx in (-1, 1):
        cylinder(0.02, 0.4, (x + sx * 0.45, y, z), (0, 90, 0), material=M("strut", "#b0b6bd", metal=0.8, rough=0.3))
        box((1.0, 0.04, 0.5), (x + sx * 1.15, y, z), material=M("panel", "#1f3f8a", metal=0.4, rough=0.2, coat=0.8), bevel=0.01)
        for g in range(4):
            box((0.01, 0.045, 0.5), (x + sx * (0.75 + g * 0.25), y, z), material=M("strut", "#b0b6bd", metal=0.8, rough=0.3), bevel=0)
    lathe([(0.0, 0.0), (0.22, 0.08), (0.23, 0.09), (0.0, 0.02)], loc=(x, y - 0.1, z - 0.55), material=M("dish", "#f4f1ea", rough=0.3))
