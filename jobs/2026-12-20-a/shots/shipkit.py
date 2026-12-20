# Shared builder for 2026-12-20-a ("Titanic could float with 4 rooms flooded. The iceberg opened 6."): shipbuilder Ved's
# design hall at a shipyard (a long glass test tank holding a cutaway model of a four-funnel liner with 16 compartments,
# a drafting table with plans, a wall poster of a liner, lifebuoys, a ship's wheel, hardhats, crates, big factory
# windows), and the shipyard canteen kitchen (counter, fridge, sink, tiled wall, a white ice cube tray and a water jug).
# Every design is our own original art. Exec'd by the shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD

_KDIR = os.path.join(ROOT, "jobs/2026-12-20-a/assets")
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


def _liner_lines(d, W, H, col, x0, y0, s, width=4):
    """A side elevation of a generic four-funnel liner (our own drawing) as lines."""
    L = 900 * s
    hull = [(x0, y0), (x0 + L, y0), (x0 + L + 60 * s, y0 - 120 * s), (x0 - 20 * s, y0 - 120 * s)]
    d.line(hull + [hull[0]], fill=col, width=width)
    d.line([(x0 - 10 * s, y0 - 60 * s), (x0 + L + 30 * s, y0 - 60 * s)], fill=col, width=max(2, width // 2))
    d.rectangle([x0 + 120 * s, y0 - 175 * s, x0 + 760 * s, y0 - 120 * s], outline=col, width=width)
    for k in range(4):
        fx = x0 + (230 + k * 150) * s
        d.polygon([(fx, y0 - 175 * s), (fx + 50 * s, y0 - 175 * s), (fx + 40 * s, y0 - 320 * s), (fx - 10 * s, y0 - 320 * s)],
                  outline=col, width=width)
    for k in range(15):                       # bulkheads
        bx = x0 + (40 + k * 57) * s
        d.line([(bx, y0 - 4 * s), (bx, y0 - 78 * s)], fill=col, width=max(2, width // 2))


def plan_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(28, 70, 128))
        for k in range(0, W, 40):
            d.line([(k, 0), (k, H)], fill=(44, 92, 150), width=1)
        for k in range(0, H, 40):
            d.line([(0, k), (W, k)], fill=(44, 92, 150), width=1)
        d.rectangle([20, 20, W - 20, H - 20], outline=(220, 236, 255), width=4)
        _liner_lines(d, W, H, (225, 240, 255), 80, 520, 1.0, 4)
        d.rectangle([W - 300, H - 130, W - 30, H - 30], outline=(220, 236, 255), width=3)
        for k in range(3):
            d.line([(W - 290, H - 110 + k * 28), (W - 60, H - 110 + k * 28)], fill=(220, 236, 255), width=3)
    return _tex("plan", (1100, 700), d_)


def poster_tex():
    def d_(im, d):
        W, H = im.size
        for yy in range(H):
            t = yy / H
            d.line([(0, yy), (W, yy)], fill=(int(240 - 40 * t), int(214 - 40 * t), int(170 - 30 * t)))
        d.rectangle([0, int(H * 0.68), W, H], fill=(36, 70, 110))
        s = 0.62
        x0, y0 = 70, int(H * 0.70)
        L = 900 * s
        d.polygon([(x0, y0), (x0 + L, y0), (x0 + L + 40, y0 - 75), (x0 - 12, y0 - 75)], fill=(26, 26, 30))
        d.polygon([(x0, y0), (x0 + L, y0), (x0 + L + 14, y0 - 26), (x0 - 4, y0 - 26)], fill=(150, 40, 34))
        d.rectangle([x0 + 70, y0 - 110, x0 + 470, y0 - 75], fill=(246, 242, 232))
        for k in range(4):
            fx = x0 + (230 + k * 150) * s
            d.polygon([(fx, y0 - 110), (fx + 32, y0 - 110), (fx + 26, y0 - 200), (fx - 6, y0 - 200)], fill=(222, 160, 60))
            d.polygon([(fx - 3, y0 - 185), (fx + 29, y0 - 185), (fx + 26, y0 - 200), (fx - 6, y0 - 200)], fill=(26, 26, 30))
        d.rectangle([14, 14, W - 14, H - 14], outline=(120, 70, 40), width=10)
    return _tex("poster", (700, 900), d_)


def tiles_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(214, 222, 220))
        for yy in range(0, H, 64):
            for xx in range(0, W, 64):
                c = (240, 236, 222) if (xx // 64 + yy // 64) % 2 else (64, 150, 170)
                d.rectangle([xx + 3, yy + 3, xx + 61, yy + 61], fill=c)
    return _tex("tiles", (1024, 512), d_)


# ------------------------------------------------------------------ props
def prism(pts2, depth, loc, material, name="prism"):
    """Extrude a 2D outline (x, z) along Y by depth, centred on y; returns the object."""
    import bmesh
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    a = [bm.verts.new((x, -depth / 2, z)) for x, z in pts2]
    b = [bm.verts.new((x, depth / 2, z)) for x, z in pts2]
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    n = len(pts2)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.data.materials.append(material)
    return o


def liner(loc=(0, 0, 0), L=3.0, Wd=0.36, H=0.5, wl=0.30, bh=0.36, name="hull"):
    """Cutaway model of a four-funnel liner, bow to +X. Its root empty sits at the stern keel (loc); the front (-Y) side
    of the hull is cut away so the 16 compartments show. Returns dict(root, comps=[(x0, x1)], water=[objs], spill=[objs],
    bulk=[objs]); water/spill boxes are scaled to 0 (dry) and parented to the root. wl = waterline, bh = bulkhead top."""
    root = empty(loc, name=name + "_root")
    blk = M("hull_black", "#1d1f24", rough=0.35, coat=0.6)
    red = M("hull_red", "#9b2f26", rough=0.45, coat=0.3)
    cut = M("hull_cut", "#d8452f", rough=0.5, emit="#d8452f", emit_strength=0.25)
    inner = M("hull_inner", "#efe6d2", rough=0.7)
    white = M("deck_white", "#f6f2e8", rough=0.4, coat=0.3)
    buff = M("funnel_buff", "#dea03c", rough=0.4, coat=0.3)
    wood_d = M("deck_wood", "#c79a62", rough=0.6)
    objs = []
    t = 0.012
    x0, x1 = 0.06, L - 0.22
    # back wall (outer black above red), inner cream face
    objs.append(box((x1 - x0, t, wl * 0.62), ((x0 + x1) / 2, Wd / 2, wl * 0.31), material=red, bevel=0.0))
    objs.append(box((x1 - x0, t, H - wl * 0.62), ((x0 + x1) / 2, Wd / 2, wl * 0.62 + (H - wl * 0.62) / 2), material=blk, bevel=0.0))
    objs.append(box((x1 - x0, 0.004, H - 0.02), ((x0 + x1) / 2, Wd / 2 - t, H / 2), material=inner, bevel=0.0))
    objs.append(box((x1 - x0, Wd, t), ((x0 + x1) / 2, 0, t / 2), material=red, bevel=0.0))           # bottom
    objs.append(box((x1 - x0, Wd * 0.94, 0.006), ((x0 + x1) / 2, 0, t + 0.003), material=inner, bevel=0.0))
    # deck (a thin plate) and the cut edges along the front (glowing red-orange, the "cut" line)
    objs.append(box((x1 - x0, Wd, t), ((x0 + x1) / 2, 0, H), material=wood_d, bevel=0.0))
    objs.append(box((x1 - x0, 0.01, 0.014), ((x0 + x1) / 2, -Wd / 2, H), material=cut, bevel=0.0))
    objs.append(box((x1 - x0, 0.01, 0.014), ((x0 + x1) / 2, -Wd / 2, 0.007), material=cut, bevel=0.0))
    # stern (rounded) and bow (a tapered prism), both solid outside
    objs.append(cylinder(Wd / 2, H, (x0, 0, H / 2), material=blk, verts=32, bevel=0.0))
    bow = prism([(x1, 0), (x1 + 0.28, 0.0), (x1 + 0.34, H + 0.04), (x1, H)], Wd * 0.98, (0, 0, 0), blk, name=name + "_bow")
    bow.scale = (1, 1, 1)
    objs.append(bow)
    objs.append(prism([(x1, 0), (x1 + 0.28, 0.0), (x1 + 0.30, wl * 0.62), (x1, wl * 0.62)], Wd, (0, 0, 0), red, name=name + "_bowred"))
    # 16 compartments: 15 bulkheads up to bh (below the deck: the gap above is the whole story)
    comps, bulk = [], []
    n = 16
    w = (x1 - x0) / n
    for k in range(n + 1):
        bx = x0 + k * w
        if 0 < k < n:
            b = box((0.008, Wd - 0.03, bh), (bx, 0.0, bh / 2), material=M("bulk", "#8f97a3", rough=0.35, metal=0.6), bevel=0.0)
            bulk.append(b)
            objs.append(b)
            objs.append(box((0.016, Wd - 0.03, 0.008), (bx, 0.0, bh), material=M("bulktop", "#ffd25a", emit="#ffcf4a", emit_strength=0.6), bevel=0.0))
    for k in range(n):
        comps.append((x0 + k * w, x0 + (k + 1) * w))
    comps = comps[::-1]                        # index 0 = the bow compartment
    # a lower deck line inside (E deck), portholes along the back wall, decks above
    objs.append(box((x1 - x0, Wd - 0.03, 0.006), ((x0 + x1) / 2, 0.0, H * 0.82), material=M("tween", "#d9cfb8", rough=0.7), bevel=0.0))
    pm = M("porthole", "#ffe9b8", emit="#ffe2a0", emit_strength=1.2)
    for k in range(34):
        px = x0 + 0.05 + k * (x1 - x0 - 0.1) / 33
        objs.append(cylinder(0.011, 0.01, (px, Wd / 2 + 0.006, H * 0.9), (90, 0, 0), material=pm, verts=12, bevel=0.0))
    objs.append(box((L * 0.68, Wd * 0.8, 0.09), (L * 0.46, 0, H + 0.05), material=white, bevel=0.005))
    objs.append(box((L * 0.5, Wd * 0.7, 0.07), (L * 0.46, 0, H + 0.13), material=white, bevel=0.005))
    for k in range(30):
        px = L * 0.14 + k * L * 0.64 / 29
        objs.append(box((0.03, 0.004, 0.022), (px, -Wd * 0.4 - 0.002, H + 0.06), material=pm, bevel=0.0))
    for k in range(4):
        fx = L * (0.27 + k * 0.135)
        f = cylinder(0.05, 0.3, (fx, 0, H + 0.3), material=buff, verts=24, bevel=0.004)
        f.rotation_euler = (0, math.radians(-8), 0)
        objs.append(f)
        c = cylinder(0.052, 0.05, (fx - 0.017, 0, H + 0.43), material=blk, verts=24, bevel=0.003)
        c.rotation_euler = (0, math.radians(-8), 0)
        objs.append(c)
    for mx in (L * 0.1, L * 0.86):
        objs.append(cylinder(0.006, 0.55, (mx, 0, H + 0.28), material=M("mast", "#6a4a2a"), verts=8, bevel=0.0))
    # flood water (dry = scaled to 0) and spill sheets over each bulkhead top
    wm = M("flood", "#0d4fd6", rough=0.08, alpha=0.96, emit="#1f6bff", emit_strength=1.4, coat=0.6)
    sm = M("spill", "#7fd0ff", rough=0.08, alpha=0.9, emit="#7fd0ff", emit_strength=2.5)
    water, spill = [], []
    for i, (a, b) in enumerate(comps):
        o = box((b - a - 0.01, Wd - 0.05, 1.0), ((a + b) / 2, 0.0, 0.0), material=wm, bevel=0.0, name=f"flood{i}")
        o.scale = (1, 1, 0.0001)
        water.append(o)
        objs.append(o)
        s = box((0.03, Wd - 0.06, 0.05), (a, 0.0, bh + 0.02), material=sm, bevel=0.01, name=f"spill{i}")
        s.scale = (0.0001, 0.0001, 0.0001)
        spill.append(s)
        objs.append(s)
    for o in objs:
        o.parent = root
    return dict(root=root, comps=comps, water=water, spill=spill, bulk=bulk, wl=wl, bh=bh, H=H, Wd=Wd, L=L)


def flood(h, i, t0, t1, level):
    """Animate compartment i's water from dry (t0) to `level` (local z top) at t1."""
    o = h["water"][i]
    key(o, 0, scale=(1, 1, 0.0001), loc=(o.location.x, o.location.y, 0.0), ease="LINEAR")
    key(o, t0, scale=(1, 1, 0.0001), loc=(o.location.x, o.location.y, 0.0), ease="LINEAR")
    key(o, t1, scale=(1, 1, level), loc=(o.location.x, o.location.y, level / 2 + 0.012), ease="EASE_OUT")


def spill_on(h, i, t0, t1):
    s = h["spill"][i]
    key(s, 0, scale=(0.0001, 0.0001, 0.0001), ease="LINEAR")
    key(s, t0, scale=(0.0001, 0.0001, 0.0001), ease="LINEAR")
    key(s, t0 + 0.2, scale=(1, 1, 1), ease="EASE_OUT")
    key(s, t1, scale=(1, 1, 1), ease="LINEAR")
    key(s, t1 + 0.3, scale=(0.0001, 0.0001, 0.0001), ease="EASE_IN")


def iceberg(loc, s=0.32, name="berg"):
    o = sphere(s, loc, scale=(1.4, 0.8, 1.2), material=M("ice", "#e8f6ff", rough=0.35, coat=0.5, sss=0.3, noise_bump=1.5), seg=10, name=name)
    try:
        bpy.context.view_layer.objects.active = o
        mod = o.modifiers.new("dec", "DECIMATE")
        mod.ratio = 0.25
    except Exception:
        pass
    return o


def lifebuoy(loc, rot=(90, 0, 0), r=0.24):
    x, y, z = loc
    rr = M("buoy_red", "#e0402e", rough=0.5)
    ww = M("buoy_white", "#f6f2e8", rough=0.5)
    ring = torus(r, r * 0.28, loc, rot, material=rr)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        b = box((r * 0.7, r * 0.7, r * 0.18), (0, 0, 0), material=ww, bevel=0.01)
        b.parent = ring
        b.location = (r * math.cos(a), r * math.sin(a), 0)
        b.rotation_euler = (0, 0, a)
    return ring


def ships_wheel(loc, r=0.32):
    x, y, z = loc
    wd = wood("#8a5a30", "#5a3418", name="wheel_wood", scale=5.0, rough=0.4)
    torus(r, 0.025, loc, (90, 0, 0), material=wd)
    cylinder(0.06, 0.06, loc, (90, 0, 0), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    for k in range(8):
        a = k * math.pi / 4
        sp = cylinder(0.012, r * 2.5, loc, (90, 0, 0), material=wd, verts=8)
        sp.rotation_euler = (math.radians(90), math.radians(k * 45), 0)


def hardhat(loc, col="#f2b62a"):
    x, y, z = loc
    hm = M("hat" + col, col, rough=0.3, coat=0.6)
    sphere(0.12, (x, y, z), scale=(1, 1.1, 0.75), material=hm, seg=24)
    cylinder(0.15, 0.012, (x, y + 0.02, z - 0.02), material=hm, verts=32)


def crate(loc, s=0.45, rz=0):
    box((s, s, s), (loc[0], loc[1], loc[2] + s / 2), (0, 0, rz), material=wood("#b88452", "#8a5a34", name="crate"), bevel=0.01)


def drafting_table(loc, rz=0):
    x, y, z = loc
    st = M("steel", "#4b5560", metal=0.7, rough=0.35)
    for dx in (-0.5, 0.5):
        cylinder(0.025, 0.9, (x + dx, y, 0.45), material=st, verts=12)
    top = box((1.3, 0.85, 0.03), (x, y, 0.95), (math.radians(0) if False else 0, 0, rz), material=wood("#d8c098", "#b09068", name="dtop", scale=3.0), bevel=0.01)
    top.rotation_euler = (math.radians(-18), 0, math.radians(rz))
    pl = plane(1.1, 0.7, (0, 0, 0), material=M("plan", "#ffffff", rough=0.7, image=plan_tex()))
    pl.parent = top
    pl.location = (0, 0, 0.0175)
    pl.rotation_euler = (0, 0, 0)
    for k, col in enumerate(("#f4f1ea", "#cfe2ff", "#f4f1ea")):
        c = cylinder(0.035, 0.7, (x + 0.75 + k * 0.08, y + 0.2, 0.36), material=M("roll" + col, col, rough=0.7), verts=16)
        c.rotation_euler = (math.radians(8 * (k - 1)), math.radians(6), 0)
    cylinder(0.14, 0.4, (x + 0.83, y + 0.2, 0.2), material=st, verts=24)


def pendant(px, py, z=3.0, drop=0.8):
    cylinder(0.006, drop, (px, py, z - drop / 2 + 0.1), material=M("cord", "#111111"), verts=6)
    lathe([(0.0, 0.0), (0.3, 0.0), (0.14, 0.2), (0.03, 0.24), (0.0, 0.24)], loc=(px, py, z - drop),
          material=M("pshade", "#2f6a54", rough=0.35, coat=0.5))
    sphere(0.07, (px, py, z - drop + 0.01), material=M("pbulb", "#fff4d0", emit="#fff1c8", emit_strength=9), seg=16)


# ------------------------------------------------------------------ sets
TANK = dict(x0=-1.9, x1=1.9, y0=1.15, y1=2.05, zb=0.72, zt=1.62)
HULL_AT = (-1.55, 1.6, 0.86)    # stern keel of the model in the tank; bow toward +X (x ~1.6)
WATER_Z = 0.86 + 0.30           # the tank's water surface = the model's waterline


def hall(hdri=0.3, berg=False):
    """The shipyard design hall. x -3.6..3.6, y -5..4.2, ceiling 3.4. Test tank on a stand along the back (x -1.9..1.9,
    y 1.15..2.05, rim z 1.62) with the cutaway liner (stern keel HULL_AT, bow at x ~1.6); drafting table (-2.5, 0.2);
    poster + windows on the back wall; wheel and lifebuoy on the right wall; crates (2.8, 2.6). Open floor for people:
    x -2.0..2.4, y -3.5..0.6. Returns the hull dict."""
    world_hdri("studio", hdri, backdrop=None)
    world_color("#f2e6d4", 0.35)
    plane(7.4, 9.6, (0, -0.4, 0), material=wood("#a06a3e", "#72482a", name="hall_floor", scale=3.0, rough=0.32), name="floor")
    wall = M("hall_wall", "#355a6c", rough=0.85)
    wall2 = M("hall_wall2", "#e3c99c", rough=0.85)
    box((7.4, 0.2, 3.4), (0, 4.3, 1.7), material=wall, bevel=0, name="wall_b")
    box((0.2, 9.6, 3.4), (-3.7, -0.4, 1.7), material=wall2, bevel=0, name="wall_l")
    box((0.2, 9.6, 3.4), (3.7, -0.4, 1.7), material=wall2, bevel=0, name="wall_r")
    box((7.4, 0.2, 3.4), (0, -5.2, 1.7), material=wall2, bevel=0, name="wall_f")
    plane(7.4, 9.6, (0, -0.4, 3.4), rot=(180, 0, 0), material=M("hall_ceil", "#d8cbb4", rough=0.9))
    pnl = M("hall_dado", "#7a3a2a", rough=0.6)
    box((7.2, 0.05, 0.9), (0, 4.18, 0.45), material=pnl, bevel=0.01)
    for wx in (-3.58, 3.58):
        box((0.05, 9.4, 0.9), (wx, -0.4, 0.45), material=pnl, bevel=0.01)
    for by in (-4.0, -2.2, -0.4, 1.4, 3.2):                               # steel roof beams
        box((7.2, 0.18, 0.22), (0, by, 3.28), material=M("beam", "#5a6670", metal=0.5, rough=0.4), bevel=0.01)
    # big factory windows on the back wall (left and right of the poster), daylight through them
    wl = M("winlight", "#eaf3ff", emit="#e6f0ff", emit_strength=1.7)
    fr = M("wframe", "#4a5560", metal=0.4, rough=0.4)
    for wx in (-2.45, 2.45):
        box((1.6, 0.08, 1.5), (wx, 4.2, 2.35), material=fr, bevel=0.01)
        plane(1.5, 1.4, (wx, 4.15, 2.35), (90, 0, 0), material=wl)
        for k in range(1, 4):
            box((0.03, 0.05, 1.4), (wx - 0.75 + k * 0.375, 4.12, 2.35), material=fr, bevel=0.0)
        box((1.5, 0.05, 0.03), (wx, 4.12, 2.35), material=fr, bevel=0.0)
        area_light((wx, 3.6, 2.4), (wx * 0.3, 0.0, 0.8), 420, 1.5, "#e8f0ff", "win")
    # the poster (centre back wall, above the tank)
    box((1.0, 0.04, 1.28), (0, 4.18, 2.45), material=M("pframe", "#6e4224", rough=0.4), bevel=0.01)
    plane(0.9, 1.16, (0, 4.15, 2.45), (90, 0, 0), material=M("poster", "#ffffff", rough=0.7, image=poster_tex()))
    # the test tank: steel stand, glass walls (faint), water to the waterline, a dark tank floor
    st = M("tank_steel", "#3d4a56", metal=0.6, rough=0.35)
    T = TANK
    cx, cy = (T["x0"] + T["x1"]) / 2, (T["y0"] + T["y1"]) / 2
    lx, ly = T["x1"] - T["x0"], T["y1"] - T["y0"]
    box((lx + 0.1, ly + 0.1, 0.1), (cx, cy, T["zb"] - 0.05), material=st, bevel=0.01)
    for dx in (T["x0"] + 0.1, cx, T["x1"] - 0.1):
        for dy in (T["y0"] + 0.08, T["y1"] - 0.08):
            box((0.08, 0.08, T["zb"] - 0.1), (dx, dy, (T["zb"] - 0.1) / 2), material=st, bevel=0.005)
    box((lx, ly, 0.02), (cx, cy, T["zb"] + 0.01), material=M("tank_floor", "#20405a", rough=0.6), bevel=0.0)
    gl = M("tank_glass", "#dff4ff", rough=0.05, alpha=0.1, coat=1.0)
    box((lx, 0.012, T["zt"] - T["zb"]), (cx, T["y1"], (T["zt"] + T["zb"]) / 2), material=gl, bevel=0.0)
    box((0.012, ly, T["zt"] - T["zb"]), (T["x0"], cy, (T["zt"] + T["zb"]) / 2), material=gl, bevel=0.0)
    box((0.012, ly, T["zt"] - T["zb"]), (T["x1"], cy, (T["zt"] + T["zb"]) / 2), material=gl, bevel=0.0)
    for (ax, ay, sx, sy) in ((cx, T["y1"], lx, 0.03), (T["x0"], cy, 0.03, ly), (T["x1"], cy, 0.03, ly), (cx, T["y0"], lx, 0.03)):
        box((sx + 0.02, sy + 0.02, 0.03), (ax, ay, T["zt"]), material=st, bevel=0.003)
    wtr = M("tank_water", "#8fd0e8", rough=0.04, alpha=0.16, coat=1.0)
    box((lx - 0.02, ly - 0.02, WATER_Z - T["zb"]), (cx, cy, (WATER_Z + T["zb"]) / 2 - 0.004), material=wtr, bevel=0.0, name="tank_water")
    plane(lx - 0.02, ly - 0.02, (cx, cy, WATER_Z - 0.002), material=M("water_top", "#7ac8ea", rough=0.02, alpha=0.45, coat=1.0, noise_bump=0.15))
    h = liner(HULL_AT)
    if berg:
        iceberg((2.25, 1.35, 1.12), 0.24, name="berg")
    # brass plaque on the stand (no words), a small spotlight rail above the tank
    box((0.5, 0.02, 0.14), (cx, T["y0"] - 0.06, T["zb"] - 0.32), material=M("brass", "#d9a441", metal=1.0, rough=0.25), bevel=0.005)
    for sx in (-1.4, 0.0, 1.4):
        spot_light((sx, 0.2, 3.1), (sx * 0.9, 1.6, 1.1), 900, 32, 0.4, 0.05, "#fff1dc", f"tspot{sx}")
    # drafting table, a stool, rolled plans
    drafting_table((-2.5, 0.2, 0), rz=12)
    cylinder(0.2, 0.04, (-2.2, -0.5, 0.65), material=M("stool", "#2f6a54", rough=0.5))
    cylinder(0.03, 0.63, (-2.2, -0.5, 0.32), material=M("steel", "#4b5560", metal=0.7, rough=0.35))
    # right wall: ship's wheel and a lifebuoy; a hardhat shelf with three hats; crates
    ships_wheel((3.56, 0.4, 1.9))
    lifebuoy((3.56, 1.6, 1.75), rot=(0, 90, 0))
    box((0.3, 1.2, 0.04), (3.45, -1.0, 1.55), material=wood("#7a4a26", "#4a2a12", name="shelf"), bevel=0.005)
    for k, col in enumerate(("#f2b62a", "#ffffff", "#e0402e")):
        hardhat((3.42, -1.4 + k * 0.4, 1.66), col)
    lifebuoy((-3.56, -1.6, 1.8), rot=(0, 90, 0), r=0.22)
    box((0.35, 2.2, 0.04), (-3.45, 1.6, 1.45), material=wood("#7a4a26", "#4a2a12", name="shelf"), bevel=0.005)
    for k, col in enumerate(("#c0392b", "#2f6a8a", "#f2b62a", "#3a8a5a")):
        yk = 0.7 + k * 0.55
        box((0.12, 0.42, 0.07), (-3.45, yk, 1.51), material=M("mh" + col, col, rough=0.35, coat=0.5), bevel=0.02)
        box((0.08, 0.22, 0.05), (-3.45, yk, 1.57), material=M("deck_white", "#f6f2e8", rough=0.4, coat=0.3), bevel=0.01)
        cylinder(0.02, 0.08, (-3.45, yk + 0.03, 1.63), material=M("funnel_buff", "#dea03c", rough=0.4, coat=0.3), verts=12)
    for k in range(5):
        torus(0.28 - k * 0.002, 0.035, (1.9, -0.2 if False else 3.4, 0.04 + k * 0.07), material=M("rope", "#c9a46a", rough=0.9, noise_bump=1.0))
    crate((2.8, 2.7, 0), 0.6, 8)
    crate((2.75, 2.65, 0.6), 0.4, -10)
    crate((-3.0, 2.8, 0), 0.5, -6)
    cylinder(0.22, 0.8, (3.0, 3.6, 0.4), material=M("drum", "#2f6a8a", rough=0.4, coat=0.3), verts=32)
    # chain and hook hanging from a beam (shipyard feel)
    for k in range(9):
        torus(0.035, 0.009, (-1.2, 3.2, 3.15 - k * 0.06), (90 * (k % 2), 0, 90 * (k % 2)), material=M("chain", "#6a7078", metal=0.8, rough=0.3))
    torus(0.07, 0.018, (-1.2, 3.2, 2.58), (90, 0, 0), material=M("chain", "#6a7078", metal=0.8, rough=0.3))
    for px, py in ((-1.4, -1.4), (1.4, -1.4), (0.0, -3.2)):
        pendant(px, py, 3.3, 0.9)
    area_light((0.0, -1.0, 3.25), (0, 0.6, 0), 650, 5.5, "#fff0d8", "top")
    area_light((2.0, -4.6, 2.2), (0, 1.5, 1.0), 360, 4.0, "#e4ecff", "fill")
    return h


def ice_tray(loc=(0, 0, 0), rows=2, cols=7, cell=0.038, name="tray"):
    """A white ice cube tray (our own design), long axis X. Root empty at the tray's centre bottom. Returns dict with
    root, water boxes per cell (dry = scale 0) in fill order (from -X end along row 0 then row 1), spill sheets."""
    root = empty(loc, name=name + "_root")
    pm = M("tray", "#f1f5f8", rough=0.25, coat=0.6, sss=0.1)
    rim = M("tray_rim", "#bfe3f2", rough=0.25, coat=0.6)
    wall = 0.004
    W, D, Hh = cols * cell, rows * cell, cell * 0.74
    objs = [box((W + 0.01, D + 0.01, 0.004), (0, 0, 0.002), material=pm, bevel=0.0)]
    for k in range(cols + 1):
        x = -W / 2 + k * cell
        hh = Hh if k in (0, cols) else Hh * 0.72
        objs.append(box((wall, D, hh), (x, 0, hh / 2), material=pm, bevel=0.0))
    for r in range(rows + 1):
        y = -D / 2 + r * cell
        hh = Hh if r in (0, rows) else Hh * 0.72
        objs.append(box((W, wall, hh), (0, y, hh / 2), material=pm, bevel=0.0))
    for (sx, sy, px, py) in ((W + 0.02, 0.008, 0, -D / 2 - 0.006), (W + 0.02, 0.008, 0, D / 2 + 0.006),
                             (0.008, D + 0.02, -W / 2 - 0.006, 0), (0.008, D + 0.02, W / 2 + 0.006, 0)):
        objs.append(box((sx, sy, 0.004), (px, py, Hh), material=rim, bevel=0.0))
    wm = M("trayw", "#0d4fd6", rough=0.05, alpha=0.92, emit="#1f6bff", emit_strength=1.2, coat=0.8)
    sm = M("trays", "#7fd0ff", rough=0.05, alpha=0.9, emit="#7fd0ff", emit_strength=2.5)
    water, spill = [], []
    order = [(0, c) for c in range(cols)] + [(1, c) for c in range(cols - 1, -1, -1)]
    for r, c in order:
        x = -W / 2 + (c + 0.5) * cell
        y = -D / 2 + (r + 0.5) * cell
        o = box((cell - wall * 1.6, cell - wall * 1.6, 1.0), (x, y, 0.0), material=wm, bevel=0.0)
        o.scale = (1, 1, 0.0001)
        water.append(o)
        s = box((0.008, cell * 0.7, 0.008), (x + cell / 2, y, Hh * 0.72 + 0.003), material=sm, bevel=0.002)
        s.scale = (0.0001, 0.0001, 0.0001)
        spill.append(s)
        objs += [o, s]
    for o in objs:
        o.parent = root
    return dict(root=root, water=water, spill=spill, cellh=Hh * 0.72, order=order)


def canteen(hdri=0.3):
    """The shipyard canteen kitchen. x -3..3, y -4..2.2, ceiling 3.0. Counter along the back wall (top z 0.92, front edge
    y 1.25), fridge (-2.3, 1.7), sink (1.6, 1.65), window above the sink; ice tray on the counter at (-0.1, 1.62);
    water jug (0.35, 1.68). Open floor for people: x -2.0..2.0, y -3.0..0.8."""
    world_hdri("studio", hdri, backdrop=None)
    world_color("#f2e6d4", 0.35)
    plane(6.4, 6.8, (0, -1.0, 0), material=M("lino", "#a8503e", rough=0.45, noise_bump=0.2), name="floor")
    tiles = M("tiles", "#ffffff", rough=0.35, coat=0.4, image=tiles_tex())
    w2 = M("can_wall", "#f0c878", rough=0.85)
    box((6.4, 0.2, 3.0), (0, 2.3, 1.5), material=w2, bevel=0, name="wall_b")
    plane(6.0, 0.9, (0, 2.19, 1.38), (90, 0, 0), material=tiles)
    box((0.2, 6.8, 3.0), (-3.2, -1.0, 1.5), material=w2, bevel=0)
    box((0.2, 6.8, 3.0), (3.2, -1.0, 1.5), material=w2, bevel=0)
    box((6.4, 0.2, 3.0), (0, -4.4, 1.5), material=w2, bevel=0)
    plane(6.4, 6.8, (0, -1.0, 3.0), rot=(180, 0, 0), material=M("can_ceil", "#f6f0e4", rough=0.9))
    cab = M("cab", "#2f6a8a", rough=0.4, coat=0.3)
    box((5.2, 0.9, 0.86), (0.3, 1.75, 0.43), material=cab, bevel=0.01)
    for k in range(6):
        box((0.8, 0.02, 0.7), (-2.0 + 0.3 + k * 0.86 + 0.3, 1.29, 0.45), material=M("cabdoor", "#3a7a9a", rough=0.4, coat=0.3), bevel=0.01)
        box((0.12, 0.03, 0.02), (-2.0 + 0.3 + k * 0.86 + 0.3, 1.27, 0.75), material=M("steel", "#9aa4ae", metal=0.8, rough=0.3), bevel=0.0)
    box((5.3, 0.96, 0.05), (0.3, 1.72, 0.9), material=wood("#c8955a", "#9a6a3a", name="ctop", scale=5.0, rough=0.35), bevel=0.01)
    # upper cupboards and a shelf with mugs
    box((2.2, 0.4, 0.7), (-0.9, 2.0, 2.35), material=cab, bevel=0.01)
    box((1.6, 0.25, 0.03), (1.5, 2.1, 1.95), material=wood("#a8743f", "#7a4e2a", name="mshelf"), bevel=0.0)
    for k, col in enumerate(("#e0402e", "#f2b62a", "#ffffff", "#2f6a8a", "#3a8a5a")):
        lathe([(0.0, 0.0), (0.045, 0.0), (0.05, 0.1), (0.0, 0.1)], loc=(0.9 + k * 0.28, 2.08, 1.97), material=M("mug" + col, col, rough=0.25, coat=0.7))
    # fridge (no brand)
    fr = M("fridge", "#eef2f4", rough=0.25, coat=0.6)
    box((0.9, 0.8, 1.9), (-2.45, 1.75, 0.95), material=fr, bevel=0.03)
    box((0.86, 0.02, 0.01), (-2.45, 1.34, 1.3), material=M("gap", "#9aa4ae"), bevel=0.0)
    box((0.04, 0.04, 0.5), (-2.1, 1.32, 1.0), material=M("steel", "#9aa4ae", metal=0.8, rough=0.3), bevel=0.01)
    # sink + tap, window with daylight
    box((0.7, 0.5, 0.05), (1.6, 1.65, 0.905), material=M("sinkm", "#b8c2ca", metal=0.8, rough=0.25), bevel=0.01)
    cylinder(0.015, 0.3, (1.6, 1.95, 1.07), material=M("steel", "#9aa4ae", metal=0.8, rough=0.3), verts=12)
    box((1.3, 0.06, 0.95), (1.6, 2.2, 2.0), material=M("wframe2", "#f4f1ea", rough=0.4), bevel=0.02)
    plane(1.2, 0.85, (1.6, 2.16, 2.0), (90, 0, 0), material=M("winlight", "#eaf3ff", emit="#e6f0ff", emit_strength=1.7))
    area_light((1.6, 1.6, 2.1), (0.0, -1.0, 0.9), 360, 1.2, "#e8f0ff", "win")
    # kettle, bread box, a radio, a plant
    lathe([(0.0, 0.0), (0.11, 0.0), (0.12, 0.12), (0.07, 0.22), (0.0, 0.23)], loc=(-1.3, 1.75, 0.925), material=M("kettle", "#e0402e", rough=0.25, coat=0.7))
    box((0.4, 0.28, 0.24), (-1.85, 1.85, 1.045), material=wood("#a8743f", "#7a4e2a", name="bread"), bevel=0.02)
    box((0.34, 0.16, 0.2), (2.4, 1.9, 1.02), material=M("radio", "#3a8a5a", rough=0.4, coat=0.4), bevel=0.02)
    cylinder(0.06, 0.14, (2.75, 1.85, 0.995), material=M("pot", "#c97a4a", rough=0.6), verts=16)
    for k in range(7):
        a = k * math.pi * 2 / 7
        sphere(0.06, (2.75 + 0.06 * math.cos(a), 1.85 + 0.06 * math.sin(a), 1.12 + 0.03 * (k % 2)), material=M("leaf", "#3a8a4a", rough=0.6), seg=10)
    # the tray and the jug
    tr = ice_tray((-0.1, 1.62, 0.925))
    jug = lathe([(0.0, 0.0), (0.07, 0.0), (0.08, 0.12), (0.06, 0.2), (0.075, 0.24), (0.0, 0.24)], loc=(0.35, 1.68, 0.925),
                material=M("jug", "#e6f6ff", rough=0.05, alpha=0.4, coat=1.0), name="jug")
    box((0.13, 0.13, 0.12), (0.35, 1.68, 0.99), material=M("jugw", "#58b4ec", alpha=0.6, rough=0.05), bevel=0.03)
    pendant(-0.3, 0.6, 3.0, 0.8)
    pendant(1.4, -1.6, 3.0, 0.8)
    area_light((0.0, -0.6, 2.9), (0, 0.8, 0), 600, 5.0, "#fff0d8", "top")
    area_light((1.8, -3.8, 2.0), (0, 1.5, 1.0), 320, 3.5, "#e4ecff", "fill")
    return tr, jug
